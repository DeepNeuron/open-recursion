"""Bind the Lean transfer proof to all gates, buses, labelings and candidate designs."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p022.certificate import code, seq, tup, STATES
from . import lab

HERE = Path(__file__).resolve().parent
MARK = "-- Generated finite panel"


def finite():
    rows = [MARK, "set_option maxRecDepth 20000", "set_option maxHeartbeats 5000000"]
    def probe(text):
        return seq(STATES[int(i)] for i in text)
    def pins(text):
        return tup(STATES[int(i)] for i in text)
    rows.append("def triples : List (Triple Discovery.S) := " + seq(pins(t) for t in lab.TRIPLES))
    for g in "PMS":
        expected = seq(code(t) for t in lab.BITS if lab.invariant(g+t))
        rows.extend(["", f"theorem rules_{g} :",
                     f"    {seq(map(code, lab.BITS))}.filter (flips Gate.{g}) = {expected} :=",
                     "  by decide +kernel"])
    for name, (rack, _, gates) in lab.CASES.items():
        delta, = lab.old.misses(lab.old.RACKS[rack][1])
        d = code(delta)
        for order in lab.ORDERS:
            key = name + "_" + order
            bus = [probe(x) for x in lab.wiring(name, order)]
            mask = code(lab.flips(name, order))
            claims = [f"blind rack_{rack} = [{d}]", f"taps bus_{key} {d} = {mask}"]
            for g in gates:
                valid = seq(pins(t) for t in lab.TRIPLES
                            if lab.evaluate(name, order, g+t)["complete"])
                claims.append(f"triples.filter (accept {mask} Gate.{g}) = {valid}")
            rows.extend(["", f"def bus_{key} : Quad Probe := {tup(bus)}",
                         f"theorem check_{key} :", "    " + " ∧\n    ".join(claims) + " :=",
                         "  by decide +kernel"])
            if name in lab.SEALED:
                rows.extend([f"theorem blocked_{key} (f : List Bool → Bool) :",
                             f"    ¬ resolves rack_{rack} (fun x => f ({seq(bus)}.map (reading x))) :=",
                             f"  sealed (check_{key}.1) (by decide +kernel) f"])
    return "\n".join([*rows, "", "end Expansion", ""])


def check(lean):
    if not (HERE / "Expansion.lean").read_text().endswith(finite()):
        raise ValueError("Stale certification panel")
    binary = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([binary, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, LEAN_PATH=tmp)
        cmd = [binary, "-DwarningAsError=true"]
        for folder, name in [("p022", "Structure"), ("p023", "Completeness"), ("p024", "Expansion")]:
            subprocess.run([*cmd, "-o", str(Path(tmp) / (name + ".olean")), name + ".lean"],
                           cwd=HERE.parent / folder, env=env, check=True)
    print("Lean verified operator transfer, 30 labeled buses and six sealed impossibility proofs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    check(parser.parse_args().lean)

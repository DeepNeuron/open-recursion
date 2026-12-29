"""Bind the nine experimental menus to kernel-checked finite certificates."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p022.certificate import code, seq, STATES
from . import lab

HERE = Path(__file__).resolve().parent
MARK = "-- Generated finite checks"


def finite():
    text = [MARK, "set_option maxRecDepth 20000", "set_option maxHeartbeats 5000000"]
    for name in ("cycle", "relay", "switch"):
        left, _, _ = lab.apparatus(name)
        fine = code(left)
        rig = name + "_native"
        valid, = lab.old.solutions(name, "native")
        target = code(valid[4:])
        old = seq("true" if y else "false" for y in lab.old.measurements(name))
        text.extend(["", f"theorem calibration_{name} :",
                     f"    {rig}.R' false = true ∧ {rig}.R' true = false ∧",
                     f"    predictedPaths {rig} ({fine},zero) = {old} ∧",
                     f"    codes.filter (agrees {rig} {fine}) = [{target}] ∧",
                     f"    (codes.filter fun h => commutes {rig} ({fine},h)) = [{target}] :=",
                     "  by decide +kernel"])
    for name, (_, settings) in lab.RACKS.items():
        rack = seq(seq(STATES[int(i)] for i in row) for row in settings)
        invisible = seq(map(code, lab.misses(settings)))
        # Every exact blind set in lexicographic four-subset order, not just a total.
        groups = [seq(map(code, lab.misses(lab.probes(name, "native", s)))) for s in lab.DESIGNS]
        text.extend(["", f"def rack_{name} : Battery := {rack}",
                     f"theorem classify_{name} :",
                     f"    blind rack_{name} = {invisible} ∧",
                     f"    (choose 4 rack_{name}).map blind = [",
                     "      " + ",\n      ".join(",".join(groups[i:i+5]) for i in range(0, 35, 5)),
                     "    ] := by decide +kernel"])
    return "\n".join([*text, "", "end Completeness", ""])


def check(lean):
    src = HERE / "Completeness.lean"
    if not src.read_text().endswith(finite()):
        raise ValueError("Unbound experimental certificate")
    binary = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([binary, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, LEAN_PATH=tmp)
        base = [binary, "-DwarningAsError=true"]
        subprocess.run([*base, "-o", str(Path(tmp) / "Structure.olean"), "Structure.lean"],
                       cwd=HERE.parent / "p022", env=env, check=True)
        subprocess.run([*base, src.name], cwd=HERE, env=env, check=True)
    print("Lean verified the archived failure, all three calibrations and 315 four-setting batteries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    check(parser.parse_args().lean)

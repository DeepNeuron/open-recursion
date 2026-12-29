"""Generate independent Lean lower-bound checks and replay the proposed trees."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import benchmark as b, lab, panel, protocol as p


def mask(values):
    return sum(1 << i for i, v in enumerate(values) if v)


def encode(m):
    yes = mask(y == "Y" for y in m.labels)
    checks = [f"⟨{mask(row[i] == '1' for row in m.signals)}, {fee}⟩"
              for i, fee in enumerate(m.prices)]
    unknown = mask(y == "?" for y in lab.targets(m))
    return f"⟨{yes}, {', '.join(checks)}, {unknown}⟩"


def plan(code):
    first, zero, one = "ABC" if code == "N" else code[1:]
    return f"⟨'{code[0]}', {first}, {zero}, {one}⟩"


def instance(m, n, control, picks):
    values = [lab.optimum(m, tuple(i for i in lab.ALL if s & (1 << i))) for s in range(16)]
    minimum = control["minimum"]
    winner = control["winners"][0]
    flags = [str(code in control["winners"]).lower() for code in panel.PLANS]
    rows = ["[" + ", ".join(plan(r) for r in row) + "]" for row in picks]
    return [
        f"namespace M{n}", f"def g : Menu := {encode(m)}",
        f"def v : List Nat := {values}",
        "theorem labels : ambiguity g = g.unknown := by decide +kernel",
        "theorem certified : certificate g v = true := by decide +kernel",
        f"theorem minimal (t : Tree) (ok : valid g t 15 = true) : {minimum} ≤ cost g t 15 :=",
        "  lower g v certified t 15 (by decide) ok",
        f"def witness := policy g {plan(winner)}",
        f"theorem attained : valid g witness 15 = true ∧ cost g witness 15 = {minimum} := by decide +kernel",
        f"theorem enumeration : plans.map (grade g {minimum}) = [{', '.join(flags)}] := by decide +kernel",
        f"def picks : List (List Plan) := [{', '.join(rows)}]",
        f"def counts := picks.map fun row => (row.map (grade g {minimum})).count true",
        f"end M{n}"]


def render(report):
    yield "Audit", (p.HERE / "Audit.lean").read_text()
    header = ("open Audit Test\nset_option maxRecDepth 8000\n"
              "set_option maxHeartbeats 8000000\n")
    lines = ["import Audit", header, "def plans : List Plan := [" +
             ", ".join(map(plan, panel.PLANS)) + "]"]
    for i, m in enumerate(panel.PANEL):
        picks = [[report["books"][a][i][s] for s in p.SEATS] for a in p.STAGES]
        lines.extend(instance(m, i, report["controls"][i], picks))
    counts = ", ".join(f"M{i}.counts" for i in range(len(panel.PANEL)))
    scores = [report["stats"][a]["exact"] for a in p.STAGES]
    lines.extend([f"def tallies := [{counts}]",
                  "theorem primary : ([0,1,2].map fun i =>",
                  "    (tallies.map fun row => (row[i]?).getD 0).sum) =",
                  f"    {scores} := by decide +kernel"])
    yield "Evidence", "\n".join(lines) + "\n"


def check(lean="lean", emit=None):
    exe = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([exe, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        if emit is not None:
            emit.mkdir()
        for name, text in render(b.score()):
            path = Path(tmp, name + ".lean")
            path.write_text(text)
            if emit is not None:
                (emit / path.name).write_text(text)
            subprocess.run([exe, "-j1", "-DwarningAsError=true", "-o", name + ".olean",
                            path.name], cwd=tmp, env=dict(os.environ, LEAN_PATH=tmp), check=True)
            print(f"Checked {name}", flush=True)
    print("Verified 18 optima, 450 plan grades and 324 primary proposals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

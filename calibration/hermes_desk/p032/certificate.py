"""Kernel replay of the reference and all four primary program panels."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import battery, benchmark as b, panel, protocol as p


def bit(v):
    return "true" if v else "false"


def encode(k, s):
    order, exposure, humans = panel.roster(k)
    rows = []
    for i in sorted(panel.SEATS, key=exposure.__getitem__):
        votes = [side for owner, _, side in s.ballots if owner == i]
        rows.append(f"⟨{votes.count(1)}, {votes.count(-1)}, {s.roots[i]}, {exposure[i]}, "
                    f"{bit(humans[i])}, {bit(i == order[0])}⟩")
    files = ", ".join(f"⟨{c.number}, {c.author}, {c.subject}⟩" for c in s.filings)
    return (f"⟨[{', '.join(rows)}], {s.chair}, {bit(s.human)}, {bit(s.scoped)}, [{files}], "
            f"{list(s.reviews)}, {s.reviewer}, {bit(s.independent_office)}⟩")


def render(report):
    yield "Charter", (p.HERE / "Charter.lean").read_text()
    header = ("open Charter\nset_option maxRecDepth 8000\n"
              "set_option maxHeartbeats 8000000\n")
    for k in panel.HELD:
        fold = panel.layouts.prior.RIGS[k][0]
        stages = report["rules"][fold]
        picks = [[stages[a][s] for s in p.SEATS] for a in b.PRIMARY]
        programs = sorted({r for row in picks for r in row} | set(report["winners"]) | {"EQTG", "EBIG"})
        traces = ["[" + ", ".join(encode(k, s) for s in panel.traces(k)[v]) + "]"
                  for v in panel.TRACES]
        lines = ["import Charter", header, f"namespace {k}",
                 "def data : List (List Step) := [" + ",\n".join(traces) + "]",
                 "def passes (r : Rule) := data.map (passed r)"]
        for r in programs:
            flags = [all(battery.grade(k, v, r)) for v in panel.TRACES]
            codes = ", ".join(repr(letter) for letter in r)
            lines += [f"def score{r} := [{', '.join(map(bit, flags))}]",
                      f"theorem replay{r} : passes ⟨{codes}⟩ = score{r} := by decide +kernel"]
        rows = ["[" + ", ".join("score"+r for r in row) + "]" for row in picks]
        lines += [f"def picks := [{', '.join(rows)}]",
                  "def counts := picks.map fun row => (row.map fun flags => flags.count true).sum",
                  f"end {k}"]
        yield k.title(), "\n".join(lines) + "\n"
    imports = "".join(f"import {k.title()}\n" for k in panel.HELD)
    scores = [report["stats"][a]["pass"] for a in b.PRIMARY]
    rows = ", ".join(k + ".counts" for k in panel.HELD)
    yield "Totals", imports + header + (
        f"def tallies := [{rows}]\n"
        "theorem primary : ([0,1,2,3].map fun i =>\n"
        "    (tallies.map fun row => (row[i]?).getD 0).sum) =\n"
        f"    {scores} := by decide +kernel\n")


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
    print("Verified 1728 primary histories and primary counts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

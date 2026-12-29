"""Generate finite kernels from the frozen layout and role assignments."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import benchmark as b, lab, panel, protocol as p


def listing(items):
    return "[" + ", ".join(items) + "]"


def clause(s):
    return f"⟨'{s[0]}', {s[1]}, {s[2]}⟩"


def encode(code):
    return f"({clause(code[:3])}, {clause(code[3:])})"


def render(report):
    yield "Discovery", (p.HERE / "Discovery.lean").read_text()
    worlds = listing("⟨" + ", ".join(w) + "⟩" for w in panel.WORLDS)
    lines = ["import Discovery", "open Discovery Link",
             "set_option maxHeartbeats 8000000", "set_option maxRecDepth 8000",
             f"def worlds : List World := {worlds}",
             "def pairs := conflicts worlds",
             "theorem seven : pairs.length = 7 := by decide +kernel"]
    clauses = listing(clause(code) for code in lab.CLAUSES)
    winners = listing(encode(code) for code in report["baseline"]["winners"])
    lines += [f"def clauses : List Clause := {clauses}",
              "def programs := clauses.flatMap fun a => clauses.map fun b => (a,b)",
              "theorem grammar : programs.length = 729 := by decide +kernel",
              "theorem allWinners : programs.filter (perfect pairs ⟨x,y,z⟩) =",
              f"    {winners} := by decide +kernel"]
    for i, layout in enumerate(panel.LAYOUTS):
        bits = dict(zip(panel.LINKS, "xyz"))
        order = ", ".join(bits[k] for k in layout.links)
        lines += [f"namespace M{i}", f"def layout : Layout := ⟨{order}⟩"]
        rows, counts, scores = [], [], []
        for stage in p.STAGES:
            row = report["books"][stage][i]
            rows.append(listing(encode(row[role]) for role in p.SEATS))
            counts.append(report["stats"][stage]["layouts"][i])
            scores.append([b.measure(layout, row[role])["separated"] for role in p.SEATS])
        lines += [f"def picks : List (List Program) := {listing(rows)}",
                  "def separated (p : Program) := (pairs.filter fun (u,v) =>",
                  "  report layout p u != report layout p v).length",
                  "theorem scores : picks.map (List.map separated) =",
                  f"    {scores} := by decide +kernel",
                  "def results := picks.map fun row => (row.filter (perfect pairs layout)).length",
                  f"def counts : List Nat := {counts}",
                  "theorem checked : results = counts := by decide +kernel",
                  f"end M{i}"]
    totals = [report["stats"][stage]["universal"] for stage in p.STAGES]
    lines += ["def columns := " + listing(f"M{i}.counts" for i in range(len(panel.LAYOUTS))),
              "theorem primary : ([0,1,2,3].map fun i =>",
              "    (columns.map fun row => (row[i]?).getD 0).sum) =",
              f"    {totals} := by decide +kernel"]
    yield "Panel", "\n".join(lines) + "\n"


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
    print("Verified conditional sufficiency, fixed-bit impossibility, 729 programs and 144 proposals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

"""Link 034's controller semantics to the lesson bound and all recorded repairs."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p034.certificate import clause, encode, listing
from . import benchmark as b, lab, protocol as p


def mask(indices):
    return sum(1 << i for i in indices)


def trajectory(history):
    steps = listing(f"⟨{mask(r['memory'])}, {encode(r['code'])}⟩" for r in history[1:])
    return f"({encode(history[0]['code'])}, {steps})"


def render(report):
    yield "Discovery", (p.prior.HERE / "Discovery.lean").read_text()
    yield "Repair", (p.HERE / "Repair.lean").read_text()
    header = ("open Discovery Link Repair\nset_option maxHeartbeats 12000000\n"
              "set_option maxRecDepth 16000\n")

    def world(w):
        return "⟨" + ", ".join(w) + "⟩"

    pairs = listing(f"({world(u)}, {world(v)})" for u, v in lab.PAIRS)
    clauses = listing(clause(c) for c in lab.language.CLAUSES)
    lines = ["import Repair", header, f"def pairs : List Pair := {pairs}",
             "theorem collisions : pairs.all (fun (a,b) => old a == old b &&",
             "    qualifies a != qualifies b) = true := by decide +kernel",
             f"def clauses : List Clause := {clauses}",
             "def codes := clauses.flatMap fun a => clauses.map fun b => (a,b)",
             f"def masks : List Nat := {[mask(lab.failures(0, c)) for c in lab.CODES]}",
             "theorem exhaustive : codes.map (misses pairs ⟨x,y,z⟩) = masks := by decide +kernel",
             "theorem obstructionPresent : obstruction.all masks.contains = true := by decide +kernel",
             "theorem minimum (m : Fin 128) (h : forces masks m.val = true) : 6 ≤ weight m.val := by",
             "  apply necessary masks _ m h",
             "  intro n hn",
             "  exact List.contains_iff_mem.mp (List.all_eq_true.mp obstructionPresent n hn)",
             "theorem attainable : forces masks 95 = true ∧ forces masks 119 = true := by decide +kernel",
             "theorem survivors : masks.count 0 = 12 := by decide +kernel"]
    yield "Lessons", "\n".join(lines) + "\n"

    lines = ["import Lessons", header]
    for i, layout in enumerate(lab.LAYOUTS):
        axis = dict(zip(lab.panel.LINKS, "xyz"))
        order = ", ".join(axis[t] for t in layout.links)
        lines += [f"namespace M{i}", f"def layout : Layout := ⟨{order}⟩"]
        for j, arm in enumerate(p.ARMS):
            batch = report["traces"][arm][i]
            runs = listing(trajectory(batch[s]) for s in p.SEATS)
            lines += [f"def runs{j} : List Run := {runs}",
                      f"theorem verified{j} : runs{j}.all (checked pairs layout {j}) = true := by decide +kernel"]
        counts = [report["stats"][arm]["layouts"][i] for arm in p.ARMS]
        lines += [f"def counts : List Nat := {counts}",
                  "theorem totals : ([runs0,runs1,runs2].map fun rs =>",
                  "    (rs.filter (solved pairs layout)).length) = counts := by decide +kernel",
                  f"end M{i}"]
    lines.append("def columns := " + listing(f"M{i}.counts" for i in range(len(lab.LAYOUTS))))
    totals = [report["stats"][arm]["repaired"] for arm in p.ARMS]
    lines += ["theorem primary : ([0,1,2].map fun i =>",
              "    (columns.map fun row => (row[i]?).getD 0).sum) =",
              f"    {totals} := by decide +kernel"]
    yield "Repairs", "\n".join(lines) + "\n"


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
    print("Verified the minimum lesson size, 108 trajectories and all three primary totals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

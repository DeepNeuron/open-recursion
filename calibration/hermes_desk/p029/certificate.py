"""Generate Lean certificates for the frozen replay using only Std."""
import argparse
from functools import lru_cache
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p026.certificate import encode, probes
from . import benchmark as b, lab, protocol as p


def bounds(m):
    split = lab.old.tree.split

    @lru_cache(None)
    def opt(s):
        if len(s) < 2:
            return 0, 0
        options = []
        for a in lab.old.tree.available(m, s):
            x, y = map(opt, split(m, s, a))
            fee = m[a][0]
            options.append((fee + max(x[0], y[0]), len(s)*fee + x[1] + y[1]))
        return tuple(map(min, zip(*options)))

    states = {lab.CASES}
    for size in range(5, 0, -1):
        for s in sorted(states):
            if len(s) == size:
                for a in m:
                    states.update(split(m, s, a))
    return [[(list(s), opt(s)[i]) for s in sorted(states)] for i in (0, 1)]


def witnesses(k, c, rule):
    """For success check the entire numeric tie, for failure a reachable obstruction."""
    pool = lab.candidates(k, c, rule)
    bills, _, best = lab.catalogue(k, c)
    counts, _ = lab.resolve(k, pool)
    first = next(iter(counts))
    for i in counts:
        v = bills[i]
        if (max(v), sum(v)) != best:
            return (i,)
        if v != bills[first]:
            return first, i
    return pool


def render_case(k, c, case):
    m = lab.menu(k, c)
    trees = lab.library(k)[0]
    ns = f"{k}_{c}"
    lines = [f"namespace {ns}", f"def m : Menu := {probes(m)}"]
    for table, best, tag, cost, suffix in zip(
            bounds(m), case["minima"], ("w", "t"), ("cost", "total"), ("", "Sum"), strict=True):
        lines.extend([
            f"def {tag} : Nat := {best}",
            f"def {tag}Table : List (State × Nat) := {table}",
            f"theorem {tag}Check : valid{suffix} m ({tag}Table.map Prod.fst) (value {tag}Table) = true :=",
            "  by decide +kernel",
            f"theorem {tag}Minimum (a : Tree) (n : Nat) (h : {cost} m a start = some n) : {tag} ≤ n := by",
            f"  have bound := lower{suffix} {tag}Check a (by decide +kernel) h",
            f"  rw [show value {tag}Table start = {tag} by decide +kernel] at bound",
            "  exact bound"])
    groups, indices, expected = [], [], []
    for rule in lab.RULES:
        group = witnesses(k, c, rule)
        if group not in groups:
            groups.append(group)
        indices.append(groups.index(group))
        expected.append(str(case["trials"][rule]["passed"]).lower())
    for j in sorted(set().union(*groups)):
        lines.append(f"def tree{j} := {encode(m, trees[j])}")
    a = groups[0][0]  # WT minimizes worst then total.
    lines += [f"theorem attained : cost m tree{a} start = some w ∧",
              f"    total m tree{a} start = some t := by decide +kernel"]
    if c == "exchange":
        a, d = groups[0]
        lines += [f"theorem hiddenExchange : bills m tree{a} ≠ bills m tree{d} ∧",
                  f"    (bills m tree{a}).map (fun v => (List.range (w+1)).map (fun i => v.count i)) =",
                  f"    (bills m tree{d}).map (fun v => (List.range (w+1)).map (fun i => v.count i)) ∧",
                  f"    cost m tree{d} start = some w ∧ total m tree{d} start = some t :=",
                  "  by decide +kernel"]
    rows = ["[" + ", ".join(f"tree{i}" for i in group) + "]" for group in groups]
    lines += ["def groups : List (List Tree) := [" + ",\n  ".join(rows) + "]",
              f"def indices : List Nat := {indices}",
              "def outcomes : List Bool := [" + ", ".join(expected) + "]",
              "theorem verified : (indices.map fun i => groups[i]?.map (passes m w t)) =",
              "    outcomes.map some := by decide +kernel", f"end {ns}"]
    return "\n".join(lines)


def render(report):
    yield "Invariance", (p.HERE.parent / "p028/Invariance.lean").read_text()
    yield "Fairness", (p.HERE / "Fairness.lean").read_text()
    header = ("open Disambiguation Tree\nset_option maxRecDepth 8000\n"
              "set_option maxHeartbeats 8000000\n")
    counts, tests = [], []
    for k in lab.HELD:
        stage = report["rules"][lab.RIGS[k][0]]
        ids = [[lab.RULES.index(stage[key][s]) for s in p.SEATS] for key in b.PRIMARY]
        lines = ["import Fairness", header, f"def {k}Keys : List (List Nat) := {ids}"]
        for c in lab.TARIFFS:
            ns = f"{k}_{c}"
            lines.append(render_case(k, c, report["cases"][ns]))
            lines += [f"def {ns}Pass (i : Nat) := {ns}.outcomes[i]? == some true",
                      f"def {ns}Counts := {k}Keys.map fun row => (row.filter {ns}Pass).length"]
            counts.append(ns + "Counts")
            tests.append(ns + "Pass")
        yield k.title(), "\n".join(lines) + "\n"
    scores = [report["stats"][k]["passed"] for k in b.PRIMARY]
    full = [report["catalog"][r]["passed"] for r in lab.RULES]
    imports = "".join(f"import {rig.title()}\n" for rig in lab.HELD)
    yield "Totals", imports + header + (
        f"def counts := [{', '.join(counts)}]\n"
        "theorem primary : ([0,1,2,3].map fun i =>\n"
        "    (counts.map fun row => (row[i]?).getD 0).sum) =\n"
        f"    {scores} := by decide +kernel\n"
        f"def predicates : List (Nat → Bool) := [{', '.join(tests)}]\n"
        "theorem grammar : ((List.range 30).map fun i =>\n"
        "    (predicates.filter fun f => f i).length) =\n"
        f"    {full} := by decide +kernel\n")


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
    print("Verified 12 pairs of minima, exchanges, 360 rule verdicts and primary counts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

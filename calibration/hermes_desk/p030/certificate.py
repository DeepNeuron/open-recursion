"""Generate kernel-checkable bounds, symmetry obstructions and discovery counts."""
import argparse
from functools import lru_cache
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p026.certificate import encode, probes
from ..p029.certificate import bounds
from . import benchmark as b, lab, panel, protocol as p


def pair_table(m):
    """Project total-optimal trees to the two exchanged physical cases."""
    totals = {tuple(s): n for s, n in bounds(m)[1]}
    tree = panel.prior.old.tree

    @lru_cache(None)
    def pairs(s):
        if len(s) < 2:
            return {(0, 0)}
        result = set()
        for a in tree.available(m, s):
            x, y = tree.split(m, s, a)
            fee = m[a][0]
            if totals[s] == len(s)*fee + totals[x] + totals[y]:
                result.update(tuple(fee*(j in s) + u[j] + v[j] for j in (0, 1))
                              for u in pairs(x) for v in pairs(y))
        return result

    return [(list(s), sorted(pairs(s))) for s in totals]


def boolean(x):
    return str(x).lower()


def render_case(k, c, case):
    m = panel.menu(k, c)
    trees = panel.bank(k, c)[1]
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
    vectors = case["vectors"]
    mirror, blocked = len(case["group"]) > 1, not case["fixed"]
    lines += [
        f"def vectors : List (List Nat) := {list(map(list, vectors))}",
        f"def trees : List Tree := [{', '.join(encode(m, trees[v]) for v in vectors)}]",
        "theorem realized : trees.map (bills m) = vectors.map some ∧",
        "    trees.length > 0 ∧ (trees.all fun a => cost m a start == some w &&",
        "      total m a start == some t) = true := by decide +kernel",
        f"theorem symmetry : preservesTwins m = {boolean(mirror)} := by decide +kernel"]
    if blocked:
        lines += [
            f"def pairs : List (State × List Pair) := {pair_table(m)}",
            "def bank : Bank := fun s => (pairs.lookup s).getD []",
            "theorem closure : covers m (tTable.map Prod.fst) (value tTable) bank = true :=",
            "  by decide +kernel",
            "theorem impossible (a : Tree) (h : total m a start = some t) :",
            "    (pairCost m a start).1 ≠ (pairCost m a start).2 := by",
            "  rw [show t = value tTable start by decide +kernel] at h",
            "  exact obstruction tCheck closure (by decide +kernel) (by decide +kernel) a h"]
    else:
        target = case["fixed"][0]
        lines += [
            f"def witness := {encode(m, trees[target])}",
            "theorem feasible : cost m witness start = some w ∧ total m witness start = some t ∧",
            "    (preservesTwins m = true → (pairCost m witness start).1 =",
            "      (pairCost m witness start).2) := by decide +kernel"]
    picks, passed = [], []
    for r in lab.RULES:
        out = set(lab.outputs(k, c, r).values())
        if None in out and len(out) > 1:
            raise ValueError("Partial abstention")
        picks.append(sorted(vectors.index(v) for v in out if v is not None))
        passed.append(boolean(case["trials"][r] in lab.SUCCESS))
    lines += [f"def picks : List (List Nat) := {picks}",
              "def passes : List Bool := [" + ", ".join(passed) + "]",
              f"theorem checked : picks.map (correct vectors {boolean(mirror)} {boolean(blocked)})",
              "    = passes := by decide +kernel", f"end {ns}"]
    return "\n".join(lines)


def render(report):
    for mod, src in [("Invariance", "p028"), ("Fairness", "p029"), ("Canonical", "p030")]:
        yield mod, (p.HERE.parent / src / (mod + ".lean")).read_text()
    header = ("open Disambiguation Tree\nset_option maxRecDepth 8000\n"
              "set_option maxHeartbeats 12000000\n")
    folds, imports = [], []
    for f in panel.INDUSTRIES:
        tests = []
        for k in b.rigs(f):
            for c in panel.KINDS:
                ns = f"{k}_{c}"
                lines = ["import Canonical", header, render_case(k, c, report["cases"][ns])]
                tests.append(ns + ".passes")
                imports.append("import " + ns.title())
                yield ns.title(), "\n".join(lines) + "\n"
        rules = report["rules"][f]
        ids = [[lab.RULES.index(rules[key][s]) for s in p.SEATS] for key in b.PRIMARY]
        folds += [f"def {f}Keys : List (List Nat) := {ids}",
                  f"def {f}Tests := [{', '.join(tests)}]",
                  f"def {f}All (i : Nat) := {f}Tests.all fun row => row[i]? == some true",
                  f"def {f}Counts := {f}Keys.map fun row => (row.filter {f}All).length"]
    scores = [report["stats"][k]["complete"] for k in b.PRIMARY]
    winners = [lab.RULES.index(r) for r in report["winners"]]
    totals = ", ".join(f + "Counts" for f in panel.INDUSTRIES)
    predicates = ", ".join(f + "All" for f in panel.INDUSTRIES)
    yield "Totals", "\n".join(imports + [header] + folds) + (
        f"\ndef counts := [{totals}]\n"
        "theorem primary : ([0,1,2,3].map fun i =>\n"
        "    (counts.map fun row => (row[i]?).getD 0).sum) =\n"
        f"    {scores} := by decide +kernel\n"
        f"def predicates : List (Nat → Bool) := [{predicates}]\n"
        "theorem universal : ((List.range 54).filter fun i =>\n"
        f"    predicates.all fun f => f i) = {winners} := by decide +kernel\n")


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
    print("Verified 18 pairs of minima, six impossibilities, 972 verdicts and primary counts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

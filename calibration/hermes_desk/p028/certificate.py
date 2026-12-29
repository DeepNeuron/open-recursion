"""Generate small Lean modules from the replay. No external packages."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p026.certificate import encode, probes
from . import benchmark as b, lab, protocol as p

CORE = p.HERE / "Invariance.lean"


def decisions(rig, cond, rule):
    """Densely rank numeric keys, keeping exact ordering and all ties."""
    policy, checks = lab.interpreter(rig, cond)(rule)
    rows = []
    for _, scores, _ in checks:
        values = sorted(set(scores.values()))
        rows.append([(lab.LETTERS.index(a), values.index(v)) for a, v in scores.items()])
    return policy, rows


def result(case, rule):
    row = case["trials"][rule]
    return f"({max(row['paths'])},{str(row['invariant']).lower()})"


def render_case(case):
    rig, cond = case["rig"], case["condition"]
    m = lab.menu(rig, cond)
    best, witness, winner, bounds = lab.optimum(rig, cond)
    index = lab.LETTERS.index(winner)
    reachable = {lab.tree.root(m)}
    for s, _ in reversed(bounds):
        if s in reachable:
            for a in m:
                reachable.update(lab.tree.split(m, s, a))
    table = [(list(s), n) for s, n in bounds if s in reachable]
    lines = [f"namespace {rig}_{cond}", f"def m : Menu := {probes(m)}",
             f"def table : List (State × Nat) := {table}",
             f"def best : Nat := {best}", f"def winner : Nat := {index}",
             "theorem checked : valid m (table.map Prod.fst) (value table) = true :=",
             "  by decide +kernel",
             "theorem member : start ∈ table.map Prod.fst := by decide +kernel",
             "theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) : best ≤ n := by",
             "  have bound := lower checked t member h",
             "  rw [show value table start = best by decide +kernel] at bound",
             "  exact bound",
             f"theorem attained : cost m {encode(m, witness)} start = some best := by decide +kernel",
             "theorem onlyFirst (a : Nat) (l r : Tree)",
             "    (h : cost m (ask a l r) start = some best) : a = winner :=",
             "  forced checked member (by decide +kernel) a l r h"]
    indices, bank = [], []
    for rule in lab.RULES:
        policy, rows = decisions(rig, cond, rule)
        if policy != case["trials"][rule]["policy"]:
            raise ValueError("Unexpected policy")
        entry = f"({encode(m, policy)}, {rows})"
        if entry not in bank:
            bank.append(entry)
        indices.append(bank.index(entry))
    lines += ["def bank : List (Tree × List Row) := [", "  " + ",\n  ".join(bank) + "]",
              f"def indices : List Nat := {indices}",
              "def outcomes : List (Nat × Bool) := [" +
              ", ".join(result(case, rule) for rule in lab.RULES) + "]",
              "theorem verified : (indices.map fun i => bank[i]?.bind",
              "    (fun entry => replay m entry.1 entry.2)) = outcomes.map some :=",
              "  by decide +kernel", f"end {rig}_{cond}"]
    return "\n".join(lines)


def render(report):
    """One module per rig, with all 30 rules in grammar order on each menu."""
    yield "Invariance", CORE.read_text()
    header = ("open Disambiguation Tree\nset_option maxRecDepth 8000\n"
              "set_option maxHeartbeats 8000000\n")
    totals = []
    for rig in lab.HELD:
        cases = [report["cases"][f"{rig}_{c}"] for c in lab.CONDITIONS]
        lines = ["import Invariance", header, *map(render_case, cases)]
        ns = [rig + "_" + c for c in lab.CONDITIONS]
        a, d, e = [n + ".winner" for n in ns]
        lines.append(f"theorem {rig}Switches : {a} ≠ {d} ∧ {a} ≠ {e} ∧ {d} ≠ {e} := by decide +kernel")
        stage = report["rules"][cases[0]["fold"]]
        ids = [[lab.RULES.index(stage[k][s]) for s in p.SEATS] for k in b.PRIMARY]
        lines.extend([f"def {rig}Keys : List (List Nat) := {ids}",
                      f"def {rig}Pass (i : Nat) : Bool :=",
                      "  " + " &&\n  ".join(f"({n}.outcomes[i]? == some ({n}.best, true))"
                                             for n in ns),
                      f"def {rig}Counts := {rig}Keys.map fun row => (row.filter {rig}Pass).length"])
        totals.append(rig + "Counts")
        yield rig.title(), "\n".join(lines) + "\n"
    scores = [report["stats"][k]["pass_all"] for k in b.PRIMARY]
    full = [report["catalog"][r]["pass_all"] for r in lab.RULES]
    imports = "".join(f"import {rig.title()}\n" for rig in lab.HELD)
    functions = ", ".join(rig + "Pass" for rig in lab.HELD)
    yield "Totals", imports + header + (
        f"def counts := [{', '.join(totals)}]\n"
        "theorem primary : ([0,1,2,3].map fun i =>\n"
        "    (counts.map fun row => (row[i]?).getD 0).sum) =\n"
        f"    {scores} := by decide +kernel\n"
        f"def predicates : List (Nat → Bool) := [{functions}]\n"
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
    print("Verified 18 unique minimax openings and minima, 540 policies and primary counts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)

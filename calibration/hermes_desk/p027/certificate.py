"""Emit a standalone kernel certificate using the frozen PARALLAX-026 bound."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ..p026 import certificate as old
from . import benchmark as b, lab, protocol as p

SOURCE = p.HERE / "Strategy.lean"
PRELUDE = """
-- A row is one arm in seat order. Each entry indexes a compiled decision
-- tree. An absent tree, illegal experiment or wrong diagnosis gives none.
def replay (m : Menu) (bank : List Tree) (indices : List (List Nat)) :=
  indices.map fun row => row.map fun i =>
    (bank[i]?).bind fun t => cost m t [0,1,2,3,4]

-- Unique minima survive changes of labels when candidate scores are
-- preserved. For different winners each must tie the other on score.
theorem changedWinner {a b a' b' : Nat} (ha : a ≤ b) (hb : b' ≤ a')
    (first : a = a') (second : b = b') : a = b := by omega

set_option maxRecDepth 8000
set_option maxHeartbeats 8000000
-- Arm order: opening, private, shared, scrambled.
-- Seat order: quotes, charts, momentum, tape, scanner, alerts.
"""


def case_lines(name, case, stages):
    menu = case["menu"]
    best, _, _, bounds = b.base.solve(menu)
    # Close under both answers, including uninformative queries.
    reachable = {lab.tree.root(menu)}
    for s, _ in reversed(bounds):
        if s in reachable:
            for a in menu:
                reachable.update(lab.tree.split(menu, s, a))
    table = [(list(s), n) for s, n in bounds if s in reachable]
    bank = list(dict.fromkeys(case["trees"].values()))
    rules = [[stages[arm][r] for r in p.SEATS] for arm in b.PRIMARY]
    indices = [[bank.index(case["trees"][r]) for r in row] for row in rules]
    prices = [[case["worst"][r] for r in row] for row in rules]
    return [
        "", f"namespace {name}", f"def m : Menu := {old.probes(menu)}",
        f"def table : List (State × Nat) := {table}",
        "def start : State := [0,1,2,3,4]",
        "theorem checked : valid m (table.map Prod.fst) (value table) = true :=",
        "  by decide +kernel",
        "theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :",
        f"    {best} ≤ n := by",
        "  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h",
        f"  rw [show value table start = {best} by decide +kernel] at bound",
        "  exact bound",
        f"theorem attained : cost m {old.encode(menu, case['trees']['oracle'])} start = some {best} :=",
        "  by decide +kernel",
        "def bank : List Tree := [",
        "  " + ",\n  ".join(old.encode(menu, t) for t in bank) + "]",
        f"def indices : List (List Nat) := {indices}",
        f"def prices : List (List Nat) := {prices}",
        "theorem exactCosts : replay m bank indices = prices.map (List.map some) :=",
        "  by decide +kernel", f"end {name}"]


def render(report):
    core = old.SOURCE.read_text().split(old.MARK)[0]
    lines = [core + PRELUDE]
    for name, case in report["cases"].items():
        lines.extend(case_lines(name, case, report["rules"][case["fold"]]))
    lines.extend(["", "def totals (cases : List (List (List Nat))) : List Nat :=",
                  "  [0,1,2,3].map fun i => (cases.map fun rows => (rows[i]?.getD []).sum).sum"])
    groups = [("allCases", None, None)]
    groups += [(f, "industries", "fold") for f in lab.INDUSTRIES]
    groups += [(v, "views", "view") for v in lab.VIEWS]
    for name, key, field in groups:
        ids = [n + ".prices" for n, c in report["cases"].items() if not key or c[field] == name]
        stats = report["stats"]
        amounts = [stats[a][key][name] if key else stats[a]["total"] for a in b.PRIMARY]
        lines.extend([f"theorem sum_{name} : totals [{', '.join(ids)}] =",
                      f"    {amounts} := by decide +kernel"])
    return "\n".join([*lines, "", "end Disambiguation", ""])


def modules(source):
    """Check the same declarations in small, sequential Lean modules."""
    prelude, body = source.split("\nnamespace ward_a_plain\n", 1)
    yield "Bound", prelude + "\nend Disambiguation\n"
    body = "namespace ward_a_plain\n" + body
    names = []
    for rig in lab.HELD:
        for rate in lab.TARIFFS:
            end = f"end {rig}_{rate}_shuffle\n"
            block, body = body.split(end, 1)
            name = rig.title() + rate.upper()
            names.append(name)
            yield name, ("import Bound\nnamespace Disambiguation\nopen Tree\n"
                         "set_option maxRecDepth 8000\nset_option maxHeartbeats 8000000\n"
                         + block + end + "end Disambiguation\n")
    imports = "".join(f"import {name}\n" for name in names)
    yield "Totals", imports + "namespace Disambiguation\nset_option maxRecDepth 8000\n" + body


def check(lean="lean"):
    if render(b.score()) != SOURCE.read_text():
        raise ValueError("Lean certificate differs from the transcript")
    exe = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([exe, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in modules(SOURCE.read_text()):
            Path(tmp, name + ".lean").write_text(text)
            subprocess.run([exe, "-j1", "-DwarningAsError=true", "-o", name + ".olean",
                            name + ".lean"], cwd=tmp, env=dict(os.environ, LEAN_PATH=tmp),
                           check=True)
            print(f"Checked {name}", flush=True)
    print("Verified 24 adaptive minima, 576 primary tree costs and six aggregate vectors.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    check(parser.parse_args().lean)

"""Bind lower bounds, witnesses and live trees to Lean's finite statements."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import benchmark as b, lab, protocol as p

MARK = "-- Generated panel"
SOURCE = p.HERE / "Disambiguation.lean"


def probes(menu):
    return [(price, [i for i, bit in enumerate(bits) if bit == "1"])
            for price, _, _, bits in menu.values()]


def encode(menu, tree):
    if type(tree) is int:
        return f"(guess {tree})"
    a, left, right = tree
    return f"(ask {list(menu).index(a)} {encode(menu, left)} {encode(menu, right)})"


def render(report):
    lines = [SOURCE.read_text().split(MARK, 1)[0] + MARK,
             "set_option maxRecDepth 8000", "set_option maxHeartbeats 4000000",
             f"def locked : Menu := {probes(lab.LOCKED)}",
             "theorem locked_pair (t : Tree) : cost locked t [0, 1] = none :=",
             "  blocked locked (by decide +kernel) t"]
    for case, menu in lab.TASKS.items():
        data = report["cases"][case]
        best, _, _, bounds = b.solve(menu)
        start = list(lab.root(menu))
        table = [(list(s), n) for s, n in bounds]
        lines.extend(["", f"namespace {case}", f"def m : Menu := {probes(menu)}",
                      f"def table : List (State × Nat) := {table}",
                      f"def start : State := {start}",
                      "theorem checked : valid m (table.map Prod.fst) (value table) = true :=",
                      "  by decide +kernel",
                      "theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :",
                      f"    {best} ≤ n := by",
                      "  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h",
                      f"  rw [show value table start = {best} by decide +kernel] at bound",
                      "  exact bound"])
        for name, tree in data["trees"].items():
            lines.extend([f"theorem check_{name} :",
                          f"    cost m {encode(menu, tree)} start = some {data['worst'][name]} :=",
                          "  by decide +kernel"])
        lines.append(f"end {case}")
    return "\n".join([*lines, "", "end Disambiguation", ""])


def check(lean="lean"):
    if render(b.score()) != SOURCE.read_text():
        raise ValueError("Lean certificate differs from replay")
    exe = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([exe, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([exe, "-DwarningAsError=true", SOURCE], cwd=tmp, check=True)
    print("Verified 15 minima, 90 live policies, 30 greedy policies and the locked pair.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    check(parser.parse_args().lean)

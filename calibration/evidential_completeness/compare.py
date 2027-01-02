"""Cross-check every ordered four-case channel against Lean, one bit at a time."""

import subprocess
from itertools import product
from pathlib import Path

from .audit import Case, audit


def main():
    proc = subprocess.run(
        ["lean", "-DwarningAsError=true", "--run",
         str(Path(__file__).with_name("EvidentialCompleteness.lean"))],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    choices = [frozenset(i for i in range(4) if mask & (1 << i)) for mask in range(1, 16)]
    exact = singles = checked = 0
    for g, line in zip(choices, proc.stdout.splitlines(), strict=True):
        for (a, b, ab), bit in zip(product(choices, repeat=3), line, strict=True):
            cases = [Case(name, name == "ok", reports) for name, reports in
                     (("ok", g), ("A", a), ("B", b), ("AB", ab))]
            verdict = audit(cases).separable
            if str(int(verdict)) != bit:
                raise AssertionError((cases, verdict, bit))
            checked += 1
            exact += verdict
            singles += audit(cases[:3]).separable
    print(f"{checked} agree, {exact} separable, {singles} separable on singles")
    print(f"{singles - exact} lose separation when the joint fault is admitted")


if __name__ == "__main__":
    main()

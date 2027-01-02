"""Differential check and ablations. See README for assumptions and scope."""

import subprocess
from collections import Counter
from itertools import product
from pathlib import Path

from .check import Row, Scope, Status, audit

TARGET = Scope("1", "1")
REQUIRED = ("1", "2")


def alternatives(rows):
    """Explicit weaker predicates, independent of any agent implementation."""
    current = [r for r in rows if r.scope == TARGET and r.proof in REQUIRED]
    passes = [r.proof for r in current if r.status == Status.PASS]
    yield "enough current passes", len(passes) >= len(REQUIRED)
    yield "each proof passed at least once", set(passes) == set(REQUIRED)
    # Retain unanimity but forget the scope, including on failures.
    required = [r for r in rows if r.proof in REQUIRED]
    yield "ignore head and revision", (
        {r.proof for r in required} == set(REQUIRED)
        and all(r.status == Status.PASS for r in required)
    )


def main():
    source = Path(__file__).with_name("VerifiedCompletion.lean")
    result = subprocess.run(
        ["lean", "-DwarningAsError=true", "--run", str(source)],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    alphabet = [Row(TARGET, p, s) for p in REQUIRED for s in Status]
    alphabet += [
        Row(Scope(h, v), p, s)
        for h, v, p in (("0", "1", "2"), ("1", "0", "2"), ("1", "1", "3"))
        for s in (Status.PASS, Status.FAIL)
    ]
    lines = result.stdout.splitlines()
    if len(lines) != 4:
        raise ValueError(f"unexpected Lean output: {result.stdout[:200]}")
    extra, missed = Counter(), Counter()
    for n, line in enumerate(lines):
        if len(line) != len(alphabet) ** n:
            raise ValueError(f"unexpected number of reports for length {n}")
        for bit, rows in zip(line, product(alphabet, repeat=n), strict=True):
            accepted = audit(TARGET, REQUIRED, rows).verdict == "Pass"
            if bit != str(int(accepted)):
                raise AssertionError((rows, bit, accepted))
            for name, decision in alternatives(rows):
                extra[name] += int(decision and not accepted)
                missed[name] += int(accepted and not decision)
        print(f"length {n}: {len(line)} agree, {line.count('1')} accepted")
    for name in extra:
        print(f"{name}: {extra[name]} extra, {missed[name]} missed")


if __name__ == "__main__":
    main()

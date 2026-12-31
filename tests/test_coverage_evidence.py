"""Independent attack using transcript collisions, with no Bellman recurrence."""

import csv
import shutil
import subprocess
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1] / "calibration" / "coverage_evidence"
WORLDS = list(product(range(3), repeat=2))
EXACT = list(zip(*WORLDS))
BITS = [tuple(x == r for x in side) for side in EXACT for r in range(3)]
# All 6 choices of first question and 6 choices after each possible answer.
# Includes repeated questions, so early stops can be padded to depth two.
TWO = [
    tuple((root[i], (yes if root[i] else no)[i]) for i in range(9))
    for root, yes, no in product(BITS, repeat=3)
]


def separates(transcript, pairs):
    return all(transcript[i] != transcript[j] for i, j in pairs)


def fixed_cost(pairs):
    for k in range(1, 5):
        for batch in combinations(BITS, k):
            if separates(list(zip(*batch)), pairs):
                return k
    raise AssertionError("four fixed tests should suffice")


def test_no_cheaper_policy():
    with (HERE / "plans.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    mixed = [m for m in range(1, 512) if m & 10 and m & ~10]
    assert len(rows) == 381
    assert [int(row["mask"]) for row in rows] == mixed
    fixed = Counter()
    for mask, row in zip(mixed, rows):
        ids = [i for i in range(9) if mask >> i & 1]
        for bind in (False, True):
            labels = [i if bind and i in (1, 3) else int(i in (1, 3)) for i in range(9)]
            pairs = [(i, j) for i, j in combinations(ids, 2) if labels[i] != labels[j]]
            assert pairs  # No constant decision is correct.
            role = 1 if any(separates(t, pairs) for t in EXACT) else 2
            binary = 3
            if any(separates(t, pairs) for t in BITS):
                binary = 1
            elif any(separates(t, pairs) for t in TWO):
                binary = 2
            prefix = "bind_" if bind else ""
            assert int(row[prefix + "role"]) == role, (mask, bind)
            assert int(row[prefix + "binary"]) == binary, (mask, bind)
            if not bind:
                fixed[binary, fixed_cost(pairs)] += 1
    assert fixed == {(1, 1): 123, (2, 2): 210, (2, 3): 42, (3, 4): 6}


@pytest.mark.skipif(shutil.which("node") is None, reason="requires Node.js")
def test_replay_plans():
    subprocess.run(["node", "test.mjs"], cwd=HERE, check=True, timeout=30)

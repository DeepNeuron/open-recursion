from itertools import combinations, product
from pathlib import Path
import subprocess
import sys

import pytest

from research.agpi_zero_007.alignment import PAIRS, act, comparisons, decode, remember, report

ROOT = Path(__file__).resolve().parents[1] / "research/agpi_zero_007"


def test_registered_replay():
    assert subprocess.check_output([sys.executable, str(ROOT / "experiment.py")]) == (
        ROOT / "report.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT / "independent.py")], check=True)


def test_no_hidden_channels_and_all_histories():
    for w in product(range(2), repeat=5):
        base = comparisons(w)
        assert base == comparisons(tuple(1-b for b in w))
        for budget in range(3):
            m = remember(base, budget)
            for p in PAIRS:
                assert remember(report(w, (p,)), budget) == m
                reads = []

                def check(i):
                    reads.append(i)
                    return int(w[0] != w[i])

                assert act(m, p, check) == int(w[p[0]] != w[p[1]])
                assert len(reads) <= budget


def test_individually_redundant_jointly_necessary():
    a = report((0,0,0,0,0), ((0,3),))
    b = report((1,0,0,0,0), ((0,4),))
    assert a[2:] == b[2:]
    assert a[1:] != b[1:] and a[:1]+a[2:] != b[:1]+b[2:]
    assert decode(a) != decode(b)


def test_double_fault_ambiguity():
    for flips in combinations(PAIRS,2):
        with pytest.raises(ValueError):
            decode(report((0,)*5, flips))
    a = report((0,0,0,0,0), ((0,1),(0,2)))
    b = report((1,0,0,0,0), ((0,3),(0,4)))
    assert a == b


def test_fresh_comparison_must_be_reliable():
    a, b = (0,0,0,0,0), (0,1,1,0,0)
    m = remember(comparisons(a), 1)
    assert m == remember(comparisons(b), 1)
    assert act(m,(1,3),lambda i: a[i]) != act(m,(1,3),lambda i: b[i])


def test_invalid_record():
    with pytest.raises(ValueError):
        decode((0,)*9)
    with pytest.raises(ValueError):
        decode((0,)*9+(2,))

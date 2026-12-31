"""Small-tree checks independent of the large power and tail calculations."""
from fractions import Fraction as F
from itertools import product
import json
from math import comb
from pathlib import Path

import pytest
from research.hephaestus009 import renewal as r


def test_report():
    path = Path(r.__file__).with_name("report.json")
    assert path.read_text() == json.dumps(r.report(), indent=2) + "\n"


def test_passive_order():
    x = r.report()
    assert x["passive_256_zeros"] == (0, r.GRID)
    assert x["passive_same_marginal_clustered"] == (3845, 6372)
    assert x["passive_same_marginal_spread"] == (9708, 10000)
    assert r.passive([0, 1]*40) is None


def test_anytime_paths():
    # Count mass on FIRST exclusion, including at boundaries and on rare rows.
    grid = (0, 1, 2, 4)
    for start in (0, 1):
        def tree(path, a, b, mass):
            interval = r.passive(path)
            if interval is None or not interval[0] <= (a+b)*2500 <= interval[1]:
                return mass * 4**(12 - len(path))
            if len(path) == 12:
                return 0
            prev = path[-1]
            c = (a, b)[prev]
            return (tree(path+[prev], a, b, mass*(4-c)) if c < 4 else 0) + (
                tree(path+[1-prev], a, b, mass*c) if c else 0)

        for a, b in product(grid, repeat=2):
            if a+b <= 4:
                assert 20 * tree([start], a, b, 1) <= 4**11


def test_passive_rounding():
    for changes, stays in product(range(12), repeat=2):
        n = changes + stays
        lower = r.row_lower(changes, stays)
        def included(t):
            return 40*(n+1)*comb(n, changes)*t**changes*(r.GRID-t)**stays >= r.GRID**n
        assert included(lower+1)
        assert not lower or not included(lower)


@pytest.mark.parametrize("d", [2, 4, 8])
def test_challenge_law_and_worst_case(d):
    for y in range(d):
        assert sum(c != y for c in range(d)) == d-1
    for weights in product(range(3), repeat=d):
        # A point mass on the most likely sentinel minimizes detection.
        assert d*(sum(weights)-max(weights)) <= (d-1)*sum(weights)


def test_exact_binomial_coverage():
    n = 16
    for d in (2, 4, 8):
        bounds = [r.challenge_lower(d, n, k) for k in range(n+1)]
        for i in range(101):
            x, total = i*(d-1), 100*d
            bad = sum(comb(n, k)*x**k*(total-x)**(n-k) for k, lo in enumerate(bounds)
                      if lo is None or lo > 100*i)
            assert bad*100 <= total**n


def test_registered_boundary():
    for d, k, lo, n in ((2, 64, 3788, 2123), (4, 96, 4067, 1978), (8, 112, 4170, 1929)):
        assert r.challenge_lower(d, 256, k) == lo
        for tick in (lo, lo+1):
            x, total = tick*(d-1), d*r.GRID
            mass = sum(comb(256, j)*x**j*(total-x)**(256-j) for j in range(k, 257))
            assert (100*mass >= total**256) == (tick == lo+1)
        assert r.shots(lo) == n
        p = 1 - F(lo, 250*r.GRID)
        assert p**n <= F(1, 25) < p**(n-1)
    assert F(499, 500)**748 > F(22, 100)


def test_tiny_bound_and_abstentions():
    assert r.shots(1) == 8047188
    assert r.plan(8, 256, 0)["parity_shots"] is None
    assert r.plan(8, 256, 256)["parity_shots"] is None
    assert r.challenge_lower(8, 256, 256) is None
    assert r.shots(10000) == 804


def test_hidden_twin():
    # Half renewal, fresh Bernoulli(.02). No live source is needed
    # for a mechanism using a prerecorded table of dependent responses.
    # The two rows of the table can instead be generated in advance.
    tape = [(int(i == 0), int(i < 51)) for i in range(100)]
    for c in (0, 1):
        for y in (0, 1):
            assert sum(row[c] == y for row in tape) == 50*(c == y)+(1 if y else 49)


def test_challenge_leakage():
    # An input-dependent permutation always disagrees without renewal.
    assert all((c+1) % 8 != c for c in range(8))
    # A stale latch with a failed write stuck at zero mimics q=1.
    assert sum(c != 0 for c in range(8)) == 7


@pytest.mark.parametrize("bits", [[], [True], [0, 2], [0, None]])
def test_invalid_history(bits):
    with pytest.raises(ValueError):
        r.passive(bits)


@pytest.mark.parametrize("args", [(1, 10, 5), (2, 0, 0), (2, 3, 4), (8, 1, True)])
def test_invalid_challenge(args):
    with pytest.raises(ValueError):
        r.challenge_lower(*args)


def test_no_constant_map_twin():
    # Choose a half of the inputs and a value before the challenge.
    # Every response function preserves four distinct outputs.
    for y in range(8):
        maps = [[y if c//4 == half else c for c in range(8)] for half in (0, 1)]
        assert all(len(set(f)) >= 4 for f in maps)
        for c in range(8):
            assert sorted(f[c] for f in maps) == sorted((c, y))

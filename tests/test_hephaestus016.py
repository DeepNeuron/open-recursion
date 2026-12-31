"""Check order closure against shortest paths through all monotone rules."""

from collections import deque
from itertools import combinations_with_replacement

import pytest

from research.hephaestus016 import standing as s


def distance_map(history, errors):
    # One move changes a single threshold by one tick. No cone operations.
    possible = set(combinations_with_replacement(range(9), 8))
    dist = {r: 0 for r in possible
            if sum((r[h-1] >= g) != v for (g, h), v in history) <= errors}
    queue = deque(dist)
    while queue:
        row = queue.popleft()
        for i in range(8):
            for delta in (-1, 1):
                other = row[:i] + (row[i] + delta,) + row[i+1:]
                if other in possible and other not in dist:
                    dist[other] = dist[row] + 1
                    queue.append(other)
    return dist


def monotone(rule):
    for g, h in s.GRID:
        if rule & s.BIT[g, h]:
            if g > 1 and not rule & s.BIT[g-1, h]:
                return False
            if h < 8 and not rule & s.BIT[g, h+1]:
                return False
    return True


@pytest.mark.parametrize("errors,compatible,price", [(0, 81, 8), (1, 864, 4), (2, 3916, 0)])
def test_every_cell_and_budget(errors, compatible, price):
    distances = distance_map(s.HISTORY, errors)
    assert len(distances) == len(set(s.rules())) == 12870
    assert sum(d == 0 for d in distances.values()) == compatible
    bounds = s.completions(s.HISTORY, errors)
    assert s.minima(bounds, s.TARGET) == (price, 0)
    for g, h in s.GRID:
        p = (g, h)
        want = []
        for answer in (False, True):
            cost, before, after = s.certificate(bounds, p, answer)
            assert s.fits(before, s.HISTORY, errors)
            assert monotone(before) and monotone(after)
            assert bool(after & s.BIT[p]) == answer
            assert cost == (before ^ after).bit_count()
            want.append(min(d for r, d in distances.items() if (r[h-1] >= g) == answer))
            assert cost == want[-1]
        for k in range(65):
            expected = "decline" if k < want[0] else "take" if k < want[1] else "unresolved"
            assert s.verdict(s.minima(bounds, p), k) == expected


def test_shortest_additions_and_attaining_paths():
    assert s.extra_questions() == [(((3, 4), (5, 6)), 9), (((3, 5), (5, 6)), 8)]
    for qs, price in s.extra_questions():
        history = s.HISTORY + tuple((q, True) for q in qs)
        assert s.TARGET not in qs
        assert min(d for r, d in distance_map(history, 1).items() if r[6] < 3) == price
    # Each single extra answer admits an explicit retrospective fit near a take.
    pool = [p for p in s.GRID if p not in dict(s.HISTORY) and p != s.TARGET]
    assert len(pool) == 56
    for g, h in pool:
        history = s.HISTORY + (((g, h), h > g),)
        cost, before, after = s.certificate(s.completions(history, 1), s.TARGET, False)
        assert cost <= 7 and s.fits(before, history, 1)
        assert monotone(before) and monotone(after) and not (after & s.BIT[s.TARGET])


def test_scope_and_sensitivity():
    bounds = s.completions(s.HISTORY, 0)
    _, before, _ = s.certificate(bounds, s.TARGET, False)
    assert not monotone(before ^ s.BIT[s.TARGET])  # Without monotonicity one edit works.
    assert s.verdict(s.minima(bounds, s.TARGET), 64) == "unresolved"
    assert monotone(0) and monotone(s.ALL)
    weights = {p: int(p in dict(s.HISTORY)) for p in s.GRID}
    assert s.certificate(bounds, s.TARGET, False, weights)[0] == 2
    weights[s.TARGET] = 10
    assert s.certificate(bounds, s.TARGET, False, weights)[0] == 12
    weights[s.TARGET] = -1
    with pytest.raises(ValueError):
        s.certificate(bounds, s.TARGET, False, weights)


def test_contradiction_is_not_permission():
    rows = (((4, 5), True), ((3, 7), False))
    assert s.verdict(s.minima(s.completions(rows, 0), s.TARGET), 64) == "infeasible"
    assert s.verdict(s.minima(s.completions(rows, 1), s.TARGET), 0) == "unresolved"
    assert s.minima(s.completions((), 0), s.TARGET) == (0, 0)
    with pytest.raises(ValueError):
        s.completions(s.HISTORY, -1)
    with pytest.raises(ValueError):
        s.verdict((0, 0), -1)

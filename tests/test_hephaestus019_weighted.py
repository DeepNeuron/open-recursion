from functools import cache
from itertools import combinations, product

import pytest

from research.hephaestus019 import weighted as w


def test_registered_sweep():
    res = w.audit()
    assert (res["profiles"], res["budget_comparisons"], res["paired_minima"]) == (
        791, 7119, 11880)


@cache
def partitions(xs, b, labels):
    # Full set of attainable terminal partitions, no capacity or merged-pair test.
    out = {frozenset([labels])} if sum(xs) <= b else set()
    if b >= 2:
        for mask, left, right in w.cuts(xs):
            l = tuple(i for k, i in enumerate(labels) if mask & (1 << k))
            r = tuple(i for i in labels if i not in l)
            for p, q in product(partitions(left, b-1, l), partitions(right, b-1, r)):
                out.add(p | q)
    return out


@pytest.mark.parametrize("n", [2, 3, 4])
def test_mandatory_pairs_and_facts_against_transcripts(n):
    ids = tuple(range(n))
    for xs in product(range(1, 4), repeat=n):
        for b in range(1, 6):
            possible = partitions(xs, b, ids)
            if not possible:
                with pytest.raises(ValueError):
                    w.describe(xs, b)
                continue
            desc = w.describe(xs, b)
            cells = [set(c) for p in possible for c in p]
            assert desc["must_separate"] == [
                pair for pair in combinations(ids, 2)
                if not any(set(pair) <= cell for cell in cells)]
            assert desc["forced_facts"] == [
                list(l) for _, l, r in w.cuts(ids)
                if all(c <= set(l) or c <= set(r) for c in cells)]
            assert desc["first_sides"] == [
                list(l) for (_, l, _), (_, x, y) in zip(w.cuts(ids), w.cuts(xs))
                if max(w.need(x), w.need(y)) < b]


def test_named_duty_and_bridge():
    assert w.describe((1, 1, 1), 3)["direct"]
    assert w.describe((2, 1, 1), 3)["forced_facts"] == [[0]]
    bridge = w.describe((2, 2, 1), 4)
    assert bridge["must_separate"] == [(0, 1)]
    assert bridge["forced_facts"] == []
    assert w.need((2, 2, 1)) == 4
    assert w.need((2, 2, 1), True) == 5


def test_no_vacuous_obligations():
    for xs, b in [((), 2), ((1, 0), 3), ((2, 2, 1), 3), ((True,), 2)]:
        with pytest.raises(ValueError):
            w.describe(xs, b)

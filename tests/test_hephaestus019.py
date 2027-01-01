"""Cross-check labeled search, full target trees and closed form thresholds."""
from fractions import Fraction
from itertools import combinations, product

import pytest

from research.hephaestus019 import attention as a


@pytest.mark.parametrize("n", range(1, 9))
def test_capacity_and_direct(n):
    for b, (h, d) in product(range(1, 7), [(9, 4), (4, 4), (3, 4)]):
        info = a.solve(n, b, h, d)
        assert info["loss"] == a.formula(n, b, h, d)
        assert info["direct"] == (0 if b > n else min(h, d) if b == n else h)
        assert info["required"] == (info["loss"] < info["direct"])
        if info["required"]:
            assert info["first"]
        forced = a.solve(n, b, h, d, guarantee=True)
        assert forced["loss"] == (0 if n <= a.capacity(b-1) else h)


def test_attention_disappears_on_both_sides():
    info = [a.solve(4, b, 9, 4) for b in range(1, 6)]
    assert [r["required"] for r in info] == [False, False, True, True, False]
    assert [r["loss"] for r in info] == [9, 9, 4, 0, 0]


@pytest.mark.parametrize("menu", ["all", "singleton", "prefix"])
@pytest.mark.parametrize("guarantee", [False, True])
def test_trees_match_search(menu, guarantee):
    for h in (3, 4, 6, 8, 9):
        row = a.target(menu, h, 4, guarantee)
        search = a.solve(4, 3, h, 4, menu, guarantee)
        assert row["worst"] == search["loss"]
        assert bool(row["direct_optima"]) != search["required"]
        assert row["first_sides"] == sorted(map(a.label, search["first"]))


def test_no_common_answer_and_no_free_inquiry():
    assert len(a.plans()) == 1690
    best = [p for p in a.plans() if max(p.losses(9, 4)) == 4]
    assert len(best) == 12
    assert all(p.protected == p.skipped == 15 for p in best)
    assert {p.first for p in best} == {3, 5, 9}
    for i, j in combinations((1, 2, 4, 8), 2):
        assert any((i | j) in p.cells for p in best)
    assert a.target()["forced_facts"] == []
    assert a.target("prefix")["forced_facts"] == ["AB"]
    assert a.target("singleton")["worst"] == 9
    assert a.target(guarantee=True)["worst"] == 9


def test_exchange_for_all_trees_and_loss_accounting():
    for p in a.plans():
        k, s = p.protected.bit_count(), p.skipped.bit_count()
        assert 2*k <= 4+s
        assert sum(p.losses(9, 4)) == 9*(4-k) + 4*s
        if k < 4:
            assert sum(p.losses(9, 4)) > 16
        assert all(x & y == 0 for x, y in combinations(p.cells, 2))
        assert sum(p.cells) == 15


@pytest.mark.parametrize("h", [1, 3, 4, 5, 6, 7, 8, 9, 17])
def test_private_and_visible_timing(h):
    row = a.lottery(h, 4)
    assert Fraction(row["private"]) == min(Fraction(h, 2), 4)
    assert row["visible"] == min(h, 4)
    assert (Fraction(row["direct_coin"]) > Fraction(row["private"])) == (h > 8)


def test_domain():
    for x in (-1, 0, 2.5, True):
        with pytest.raises(ValueError):
            a.solve(x, 3, 9, 4)
    with pytest.raises(ValueError):
        a.solve(4, 3, 9, 4, menu="unknown")

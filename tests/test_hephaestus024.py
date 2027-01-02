"""Tests for the optical bank, rank feasibility and counterexamples."""
from itertools import combinations, permutations, product
import json
from math import comb
from pathlib import Path

import pytest

from research.hephaestus024 import replay as r
from research.hephaestus024 import synth as s

ROOT = Path(__file__).resolve().parents[1] / "research/hephaestus024"
PLANS = json.loads((ROOT / "plans.json").read_text())


def test_menu():
    assert len(s.MENU) == len(set(s.MENU)) == 40
    assert set(s.MENU).isdisjoint({tuple(-a for a in row) for row in s.MENU})
    assert len({tuple(x*x for x in w) for w in s.WORLDS}) == 1
    for row, world in product(s.MENU, s.WORLDS):
        assert r.magnitude(row, world) == r.magnitude(row, [-x for x in world])


@pytest.mark.parametrize("name", PLANS)
def test_certificates(name):
    plan = PLANS[name]
    ports = [s.MENU.index(tuple(row)) for row in plan["rows"]]
    mask = s.comparisons(plan["gap"])
    for live in combinations(ports, len(ports)-plan["loss"]):
        assert s.covers(mask, live)
    if not plan["loss"]:
        assert json.loads(json.dumps(s.minimum(plan["gap"], 0))) == plan


def test_independent_rank_replay():
    actual = r.report()
    assert json.loads(json.dumps(actual)) == json.loads((ROOT / "report.json").read_text())
    assert actual["protected_loss1"]["decoded"] == [1152]*8
    assert actual["two_losses"]["ambiguous"] == 384
    assert actual["ideal_at_half"]["ambiguous"] == 24
    assert actual["attacks"]["incoherent_images"] == 1
    assert actual["attacks"]["path_sign_mimics"] == 32


def test_opposite_comparison_criterion_exhaustive():
    # Independent interval decoder versus the pair criterion for every
    # pair of three-port vectors in a small grid, including exact ties.
    for radius2 in (0, 1, 2):
        orders = list(permutations(range(3)))
        vectors = list(product(range(5), repeat=3))
        possible = {v: {o for o in orders if r.feasible(o, v, radius2)} for v in vectors}
        for v, w in combinations(vectors, 2):
            forced = any(v[i]+radius2 < v[j] and w[j]+radius2 < w[i]
                         for i, j in permutations(range(3), 2))
            assert possible[v].isdisjoint(possible[w]) == forced


def test_common_order_requires_global_consistency():
    # Moving just from an adjacent port to its successor can miss a
    # reversal forced by the endpoints of an order.
    assert not r.feasible((0, 1, 2), (2, 1, 0), 1)
    assert r.feasible((0, 1, 2), (2, 1, 0), 2)


def test_full_menu_midpoint_obstruction():
    levels = [[r.magnitude(row, w) for row in s.MENU] for w in s.WORLDS]
    for i, j in combinations(range(8), 2):
        if sum(x != y for x, y in zip(s.WORLDS[i], s.WORLDS[j])) in (1, 3):
            order = sorted(range(40), key=lambda k: levels[i][k]+levels[j][k])
            assert {i, j} <= set(r.decode(order, levels, 2))


def test_cycle_power_normalization():
    rows = PLANS["protected"]["rows"]
    for i, j in product(range(4), repeat=2):
        assert sum(w[i]*w[j] for w in rows) == 4*(i == j)


def test_audit_budget_sizes():
    # Count by numbers of rows with one, two, three and four taps.
    def cheaper(k, limit):
        total = sum(comb(40, j) for j in range(1, k))
        for a, b, c in product(range(k+1), repeat=3):
            d = k-a-b-c
            if d >= 0 and a+2*b+3*c+4*d < limit:
                total += comb(4, a)*comb(12, b)*comb(16, c)*comb(8, d)
        return total
    lines = (ROOT / "budgets.txt").read_text().splitlines()
    for name, line in zip(("ideal", "robust", "protected"), lines, strict=True):
        plan = PLANS[name]
        assert line == f"{name} rejected {cheaper(plan['ports'], plan['taps'])} cheaper banks"


def test_two_snapshots_unknown_fixed_paths():
    from research.hephaestus024.read import changes
    rows = PLANS["protected"]["rows"]

    def order(world, wiring, lost):
        actual = [a*b for a, b in zip(world, wiring)]
        return sorted((i for i in range(8) if i != lost),
                      key=lambda i: r.magnitude(rows[i], actual))

    for x, y, mask in product(r.patterns(), repeat=3):
        expected = [k for k, a, b in zip("BCD", x[1:], y[1:]) if a != b]
        assert changes(order(x, mask, 0), order(y, mask, 7)) == expected
    # A wiring drift alone can produce a false change.
    x, y = r.patterns()[:2]
    assert changes(order(x, x, 0), order(x, y, 7)) == ["D"]


def test_readout_rejects_unlicensed_answers():
    from research.hephaestus024.read import snapshot
    assert snapshot([2, 4, 5, 1, 3, 6, 7]) == (1, 1, 1, 1)
    for bad in [[], list(range(6)), list(range(8)), [0]*7, list(range(2, 9)),
                [False, 2, 4, 5, 1, 3, 6]]:
        with pytest.raises(ValueError):
            snapshot(bad)

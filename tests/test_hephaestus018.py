"""Check the exposure model with direct profiles and integer ticket counts."""

from fractions import Fraction as Q
from itertools import combinations_with_replacement, product

import pytest

from research.hephaestus018 import precaution as p


def direct(h):
    # Separate, explicit implementation, including the uncapped comparator.
    values = [
        sum(h),
        2 + sum(min(x, 16) for x in h),
        4 + sum(min(x, 10) for x in h),
        5 + sum(min(x, 6) for x in h),
        9 + sum(min(x, 3) for x in h),
        12,
    ]
    return tuple(x - min(values) for x in values[1:])


def test_all_small_profiles():
    mix = {"light": Q(1, 5), "medium": Q(1, 5), "strong": Q(3, 5)}
    for n in (1, 2, 3):
        max_loss = 0
        for xs in combinations_with_replacement(range(18), n):
            r = direct(xs)
            actual = p.regret(xs, mix)
            assert actual == Q(r[0] + r[1] + 3*r[2], 5)
            max_loss = max(max_loss, actual)
        assert max_loss == p.worst(n, mix)


@pytest.mark.parametrize("n", range(1, 13))
def test_all_cap_breakpoints_and_global_lower_bound(n):
    # Loss is symmetric in the exposures. Enumerate multisets at all knots.
    knots = (0, 3, 6, 10, 16)
    profiles = [direct(h) for h in combinations_with_replacement(knots, n)]
    pure = [max(column) for column in zip(*profiles)]
    record = p.solve(n)
    assert record["pure_regrets"] == dict(zip(p.CAPPED, pure))
    assert record["pure_best"] == [a for a, v in zip(p.CAPPED, pure) if v == min(pure)]

    # A distribution over two states gives a lower bound for every mixture.
    # It is a proof witness, not a prior on sentience.
    high_weight = Q(3, 10) if n == 1 else Q(7, 6*n)
    lo, hi = direct([0]*n), direct([16]*n)
    floor = min((1-high_weight)*a + high_weight*b for a, b in zip(lo, hi))
    assert floor == (Q(7, 2) if n == 1 else 12 - Q(14, n))
    assert Q(record["mixed_regret"]) == floor
    assert len(record["optimal_vertices"]) == 1
    mix = {a: Q(w) for a, w in record["optimal_vertices"][0].items()}
    assert max(sum(mix.get(a, 0)*r for a, r in zip(p.CAPPED, row))
               for row in profiles) == floor
    assert p.worst(n, mix, draw_visible=True) >= min(pure)


def test_all_lotteries_up_to_twelve_tickets():
    for n in range(1, 13):
        tickets = 2 if n == 1 else n
        low, high = direct([0]*n), direct([16]*n)
        values = (max(sum(low[i] for i in plan), sum(high[i] for i in plan))
                  for plan in combinations_with_replacement(range(5), tickets))
        assert Q(min(values), tickets) == Q(p.solve(n)["mixed_regret"])


def test_one_exposure_and_timing():
    lottery = {"light": Q(1, 2), "strong": Q(1, 2)}
    assert p.endpoints(1, lottery) == (Q(7, 2), Q(7, 2))
    assert p.worst(1, lottery, draw_visible=True) == 6
    assert p.losses([16])["strong"] == 11 < p.losses([16])["stop"]
    assert p.solve(5)["pure_best"] == ["sealed", "stop"]


def test_duplicate_reports_and_distinct_exposures():
    # A report can be repeated or absent in either latent world.
    for text in ("", "I feel", "I feel " * 1000):
        possible = [(text, [0]), (text, [16])]
        for mix in p.candidates(1):
            assert max(p.regret(h, mix) for msg, h in possible if msg == text) == p.worst(1, mix)
        # Six distinct exposures could also share this transcript.
        costs = {a: max(p.regret(h, {a: 1}) for h in ([0]*6, [16]*6)) for a in p.CAPPED}
        assert min(costs, key=costs.get) == "stop"
    assert p.solve(1)["pure_best"] == ["medium"]


def test_unbounded_count_and_leakage():
    for a in p.CAPPED:
        w = p.worst(1_000_000, {a: 1})
        assert (w == 12) == (a == "stop")
    for tickets, budget, denominator in product((1, 11), (0, 1000), (1, 10**6)):
        x = (12*tickets + budget + 1)*denominator
        assert x//denominator > 12*tickets + budget
        mix = {"proceed": Q(1, tickets), "stop": Q(tickets-1, tickets)}
        assert p.worst(1, mix) is None
        assert p.regret([x], mix) * tickets > budget


def test_padding_and_exploratory_audit():
    for xs in ([0], [16], [3, 14, 0]):
        assert p.losses(xs) == p.losses(xs + [0]*10)
    pairs = {a: (p.worst(1, {a: 1}), p.worst(6, {a: 1})) for a in p.CAPPED}
    gaps = {a: max(x-4, y-12) for a, (x, y) in pairs.items()}
    assert [a for a in gaps if gaps[a] == min(gaps.values())] == ["sealed"]
    assert gaps["sealed"] == 5
    assert min(max(row) for row in pairs.values()) == 12


@pytest.mark.parametrize("bad", [{}, {"foo": 1}, {"stop": 1.0}, {"stop": 2},
                                 {"stop": 2, "light": -1}])
def test_bad_inputs(bad):
    with pytest.raises(ValueError):
        p.worst(1, bad)
    with pytest.raises(ValueError):
        p.solve(0)
    with pytest.raises(ValueError):
        p.losses([-1])


def test_only_upper_bounds_exploratory():
    # Enumerate both extremes independently for every action. Regret is
    # convex in the residual vector, so a maximum occurs at a corner.
    fees = (2, 4, 5, 9, 12)
    for n in range(1, 13):
        worst = [0]*5
        for x in (0, 1, 3, 6, 10, 16):
            ranges = [(0, n*min(x, r)) for r in (16, 10, 6, 3)]
            for ys in product(*ranges, (0,)):
                losses = [f+y for f, y in zip(fees, ys)]
                oracle = min(n*x, *losses)
                worst = [max(w, v-oracle) for w, v in zip(worst, losses)]
        assert worst == [16*n-2, 10*n+2, 6*n+3, 3*n+7, 12]
        assert min(worst) == (9 if n == 1 else 12)

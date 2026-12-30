"""Search the outcome space directly, without using the extremizer construction."""

from fractions import Fraction
from itertools import combinations, product

import pytest

from calibration.hermes_desk.cohort_drift.bounds import arm_bound, paired_bound


def rosters(n):
    return [ids for size in range(1, n + 1) for ids in combinations(range(n), size)]


def rate(bits, ids):
    return Fraction(sum(bits[i] for i in ids), len(ids))


def test_paired_all_four_ids():
    # 225 ordered roster pairs x 256 joint outcome tables.
    ids = rosters(4)
    outcomes = list(product((0, 1), repeat=4))
    lifts = {
        a: [rate(t, a) - rate(c, a) for t, c in product(outcomes, repeat=2)]
        for a in ids
    }
    for a, b in product(ids, repeat=2):
        changes = [y - x for x, y in zip(lifts[a], lifts[b])]
        bound = paired_bound(a, b)
        assert (min(changes), max(changes)) == (-bound, bound), (a, b)


def test_separate_all_three_ids():
    # 2,401 quadruples of rosters x 64 joint outcome tables.
    ids = rosters(3)
    outcomes = list(product((0, 1), repeat=3))
    deltas = {
        (a, b): [rate(bits, b) - rate(bits, a) for bits in outcomes]
        for a, b in product(ids, repeat=2)
    }
    for a, b, c, d in product(ids, repeat=4):
        changes = [t - u for t, u in product(deltas[a, b], deltas[c, d])]
        bound = arm_bound(a, b) + arm_bound(c, d)
        assert (min(changes), max(changes)) == (-bound, bound), (a, b, c, d)


def test_timeout_reversal():
    t, c = (1, 0, 1, 0), (1, 0, 0, 1)
    a, b = (0, 1, 3), (0, 1, 2)
    assert rate(t, range(4)) == rate(c, range(4)) == Fraction(1, 2)
    old, new = rate(t, a) - rate(c, a), rate(t, b) - rate(c, b)
    assert old == -Fraction(1, 3) and new == Fraction(1, 3)
    assert new - old == paired_bound(a, b) == Fraction(2, 3)


def test_membership_and_reweighting():
    assert paired_bound([1, 2], [2, 1]) == 0
    assert paired_bound([1, 2], [3, 4]) == 2
    # No replacements, yet the lift moves from -1 to 0.
    assert paired_bound([1], [1, 2]) == 1
    # Two replacements plus three extra rows, shared IDs 2 and 3.
    assert paired_bound(range(4), range(2, 9)) == Fraction(10, 7)


@pytest.mark.parametrize("invalid", [[], ["a", "a"], "id"])
def test_invalid_rosters(invalid):
    for a, b in [(invalid, ["a"]), (["a"], invalid)]:
        with pytest.raises((TypeError, ValueError)):
            paired_bound(a, b)

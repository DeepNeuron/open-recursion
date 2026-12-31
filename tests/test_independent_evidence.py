"""Independent finite search and error injection for the four-source theorem."""

from functools import cache
from itertools import combinations, product

import pytest

from calibration.independent_evidence.panel import Panel

IDS = tuple(range(4))
PAIRS = tuple(combinations(IDS, 2))
LAYOUTS = (None, *PAIRS)


def profiles():
    for truth, pair in product((0, 1), LAYOUTS):
        # One incorrect domain. Its members may report different values.
        for wrong in [(), *((i,) for i in IDS), *([pair] if pair else [])]:
            yield truth, pair, tuple(truth ^ (i in wrong) for i in IDS)


WORLDS = tuple(profiles())


def test_answer_only_boundary():
    # Test every family of possible pair links, including no possible pair.
    for bits in range(64):
        allowed = {None} | {p for j, p in enumerate(PAIRS) if bits >> j & 1}
        bad = [set(p) for p in allowed if p] + [{i} for i in IDS]
        model = Panel(list("ABCD"), [{chr(65 + i) for i in group} for group in bad])
        least = None
        for n in range(5):
            for sample in combinations(IDS, n):
                support = [set(), set()]
                for truth, pair, votes in WORLDS:
                    if pair in allowed:
                        support[truth].add(tuple(votes[i] for i in sample))
                collision = any(set(sample) <= a | b for a, b in product(bad, repeat=2))
                assert bool(support[0] & support[1]) == collision
                group = tuple(chr(65 + i) for i in sample)
                assert (model.collision(group) is not None) == collision
                if not collision and least is None:
                    least = group
                for values in product((0, 1), repeat=n):
                    t0, t1 = (values in possible for possible in support)
                    expected = {
                        (False, False): "inconsistent",
                        (False, True): "true",
                        (True, False): "false",
                        (True, True): "unresolved",
                    }[t0, t1]
                    assert model.decide(dict(zip(group, map(bool, values)))) == expected
        assert model.minimum() == least


def test_identical_reports_can_reverse_the_truth():
    votes = (1, 1, 0, 0)
    assert {(t, p) for t, p, v in WORLDS if v == votes} == {(0, (0, 1)), (1, (2, 3))}
    # Even unanimous testimony identifies no particular partition.
    assert {p for _, p, v in WORLDS if v == (1,) * 4} == set(LAYOUTS)


def minimax(errors, upfront):
    # A bit represents one complete fixed response profile. Track the number
    # of audit errors spent in each surviving profile by disjoint masks.
    full = (1 << len(WORLDS)) - 1
    positive = sum(1 << i for i, (t, _, _) in enumerate(WORLDS) if t)
    masks = [
        sum(
            1 << i
            for i, (_, p, v) in enumerate(WORLDS)
            if (v[q] if q < 4 else p == PAIRS[q - 4])
        )
        for q in range(10)
    ]

    @cache
    def can(state, budget, locked):
        live = sum(state)
        if not (live & positive and live & ~positive):
            return True
        if not budget:
            return False
        for q, mask in enumerate(masks):
            if locked and q >= 4:
                continue
            for answer in (mask, full ^ mask):
                nxt = tuple(
                    (part & answer) | (state[j - 1] & ~answer if q >= 4 and j else 0)
                    for j, part in enumerate(state)
                )
                if nxt == state or not can(
                    nxt, budget - 1, locked or (upfront and q < 4)
                ):
                    break
            else:
                return True
        return False

    start = (full,) + (0,) * errors
    result = next(n for n in range(11) if can(start, n, False))
    can.cache_clear()
    return result


def test_independent_search():
    assert len(WORLDS) == 82
    assert [minimax(e, False) for e in (0, 1)] == [5, 7]
    assert [minimax(e, True) for e in (0, 1)] == [6, 10]


def test_tie_break_and_sharpness():
    for e in range(4):
        for truth, pair, v in WORLDS:
            if sum(v) != 2:
                assert (sum(v) > 2) == truth
                continue
            query = tuple(i for i, x in enumerate(v) if x == v[0])
            for flips in product((0, 1), repeat=2 * e + 1):
                same = sum((pair == query) ^ f for f in flips) > e
                assert (v[0] ^ same == truth) == (sum(flips) <= e)


@pytest.mark.parametrize("e", range(3))
def test_upfront_error_injection(e):

    def walk(v, pair, truth, q, yes, no, spent, calls):
        if yes == e + 1 or q == 3:
            skip = 3 if q == 3 else checks[q][0]
            assert (sum(v) - v[skip] >= 2) == truth
            return calls + 3
        if no == e + 1:
            return walk(v, pair, truth, q + 1, 0, 0, spent, calls)
        assert calls < 4 * e + 3
        return max(
            walk(v, pair, truth, q, yes + b, no + 1 - b, spent + cost, calls + 1)
            for b in (0, 1)
            if spent + (cost := int(b != (checks[q] == pair))) <= e
        )

    checks = ((0, 1), (0, 2), (1, 2))
    assert max(walk(v, p, t, 0, 0, 0, 0, 0) for t, p, v in WORLDS) == 4 * e + 6


def test_inputs_and_extremes():
    for sources, scenarios in [
        ([], [set()]),
        (["A", "A"], [set()]),
        (["A"], []),
        (["A"], [{"B"}]),
        (["A"], ["A"]),
    ]:
        with pytest.raises((TypeError, ValueError)):
            Panel(sources, scenarios)
    trusted = Panel(["A", "B"], [set()])
    assert trusted.decide({}) == "unresolved"
    assert trusted.decide({"A": False, "B": True}) == "inconsistent"
    for invalid in ({"A": None}, {"A": 0}, {"C": True}):
        with pytest.raises((TypeError, ValueError)):
            trusted.decide(invalid)
    assert Panel(["A", "B"], [{"A", "B"}]).minimum() is None
    assert Panel(list("ABCDE"), combinations("ABCDE", 2)).minimum() == tuple("ABCDE")

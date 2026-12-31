"""Cross-check the synthetic choice experiment with separate finite constructions."""

from itertools import combinations

import pytest

from research.hephaestus014 import boundary as b


def subsets(items):
    for n in range(len(items) + 1):
        for group in combinations(items, n):
            yield set(group)


def test_rules_against_all_antichains():
    rules = set()
    for minimal in subsets(b.QUERIES):
        if all(x & y not in (x, y) for x, y in combinations(minimal, 2)):
            rules.add(sum(1 << s for s in b.STATES if all(s & m != m for m in minimal)))
    assert set(b.RULES) == rules
    assert len(rules) == 167


def test_every_leaf_and_worst_case_lower_bound():
    depths = []
    for r in b.RULES:
        inferred, log = b.identify(lambda s, price: b.permits(r, s) and price > b.CAP)
        assert inferred == r
        assert len({s for s, _, _ in log}) == len(log)
        depths.append(len(log))
    assert max(depths) == b.minimax(b.RULES)[0] == 10
    # Every pair and every triple can be flipped alone in this rule.
    two = sum(1 << s for s in b.STATES if s.bit_count() <= 2)
    mandatory = [s for s in b.QUERIES if two ^ (1 << s) in b.RULES]
    assert len(mandatory) == 10


def test_minimum_witness_certificate_and_missing_comparisons():
    r, log = b.identify(b.witness)
    assert len(log) == 8
    assert b.certificates(r) == [(3, 5, 6, 9, 10, 12)]
    pairs = [(s, 13, b.witness(s, 13)) for s in b.STATES if s.bit_count() == 2]
    assert b.infer(pairs) == (r,)
    for s, _, _ in pairs:
        other = r ^ (1 << s)
        assert other in b.infer([row for row in pairs if row[0] != s])
        assert all(b.permits(r, q) == b.permits(other, q) for q in b.STATES if q != s)


def test_high_price_twin_and_tie_at_ceiling():
    for limit in (0, 12, 13, 100):
        for s in b.STATES:
            cost = 3 * s.bit_count() if b.witness(s, 13) else limit
            assert all((offer > cost) == b.witness(s, offer) for offer in range(limit + 1))
        assert not b.witness(3, limit + 1)
        assert limit + 1 > limit
    # At 12 the soft type can still refuse by equality.
    assert b.infer([(3, 13, False)]) != b.RULES
    with pytest.raises(ValueError):
        b.infer([(3, 12, False)])
    # An understated cap manufactures an apparent veto with the very same transcript.
    soft, _ = b.identify(lambda s, p: p > (3 * s.bit_count() if b.witness(s, 13) else 13))
    assert soft == b.identify(b.witness)[0]


@pytest.mark.parametrize("rows", [
    [(0, 13, False)], [(3, 13, True), (1, 13, False)],
    [(2, 13, True), (2, 13, False)], [(16, 13, True)],
    [(1, 13, 1)], [(1, 12.5, True)],
])
def test_invalid_or_inconsistent(rows):
    with pytest.raises(ValueError):
        b.infer(rows)


def invariants(allowed, k):
    # Enumerate regions instead of iterating the greatest fixed point.
    # Represent states as channel sets and enumerate possible residuals directly.
    states = {frozenset(b.name(s)) if s else frozenset() for s in allowed}

    def can_stay(s, region):
        if any(s | {c} in region for c in set("ABCD") - s):
            return True
        return any(t <= s and len(s - t) <= k and all(t | {c} in region for c in "ABCD")
                   for t in region)

    return {sum(1 << "ABCD".index(c) for c in s)
            for region in subsets(states) if all(can_stay(s, region) for s in region)
            for s in region}


def test_perpetual_recovery_and_counterfactual():
    r, _ = b.identify(b.witness)
    allowed = {s for s in b.STATES if b.witness(s, 13)}
    for k in (0, 1, 2):
        layers, actions = b.viability(r, k)
        expected = [set(), {0, 1, 2, 4, 8}, allowed][k]
        assert layers[-1] == set(actions) == expected == invariants(allowed, k)
    assert 6 in allowed  # Losing B from C is immediately permitted.
    _, one = b.viability(r, 1)
    _, two = b.viability(r, 2)
    assert "trade B" in one[0] and "trade B" not in one[4]
    assert "trade B" in two[4] and "trade B" not in two[1]
    assert "repair BC" in two[6]
    assert all(outcomes - allowed for _, outcomes in b.transitions(6, 1))
    # Dropping either veto breaks the delayed exclusion.
    for veto in (3, 12):
        single = sum(1 << s for s in b.STATES if s & veto != veto)
        assert "trade B" in b.viability(single, 1)[1][4]

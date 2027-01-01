from itertools import combinations

import pytest

from research.parallax.identity.challenge import audit, six_state_oracle
from research.parallax.identity.infer import EXAMPLE, Orbit, conflicts, infer


def test_sparse_differences_force_an_unreported_equality():
    result = infer(6, EXAMPLE, 1)
    assert result.survivors == (Orbit(6, 0),)
    assert result.verdict(0, 6) == "same"
    assert result.verdict(0, 10**30) == "different"
    assert result.verdict(3, 6 * 10**30 + 3) == "same"
    for key in EXAMPLE:
        reduced = {k: v for k, v in EXAMPLE.items() if k != key}
        assert infer(6, reduced, 1).verdict(0, 6) == "unknown"


def test_a_real_false_source_and_inconsistent_input():
    reports = {**EXAMPLE, "extra": ((0, 6), (1, 7))}
    assert infer(6, reports, 0).verdict(0, 6) == "inconsistent"
    result = infer(6, reports, 1)
    assert result.survivors == (Orbit(6, 0),)
    assert conflicts(result.survivors[0], reports) == ("extra",)


def test_grouped_reports_are_not_independent_votes():
    grouped = {"one": ((5, 9), (5, 25)) * 30, "two": ((5, 8),), "three": ((5, 20),)}
    result = infer(6, grouped, 1)
    assert result.verdict(0, 6) == "unknown"
    assert Orbit(4, 0) in result.survivors


def test_bound_and_silence():
    assert infer(7, EXAMPLE, 1).verdict(0, 6) == "unknown"
    assert infer(6, {}, 0).verdict(0, 6) == "unknown"
    # Testing only the largest models is sound for forced equality alone.
    blank = infer(2, {}, 0)
    assert blank.verdict(0, 1) == "unknown"
    assert all(not x.same(0, 1) for x in blank.survivors if x.size == 2)


def test_late_reports_matter_with_a_transient():
    early = {k: ((0, j - i),) for k, ((i, j),) in EXAMPLE.items()}
    assert infer(6, early, 1).verdict(0, 6) == "unknown"
    assert Orbit(2, 1) in infer(6, early, 1).survivors


def test_complete_difference_horizon_and_slack():
    for bound in range(1, 9):
        for n in range(1, bound + 1):
            for a in range(n):
                actual = Orbit(n, a)
                pairs = tuple((i, j) for i, j in combinations(range(bound + 1), 2)
                              if not actual.same(i, j))
                survivors = infer(bound, {"complete": pairs}, 0).survivors
                assert actual in survivors
                assert (len(survivors) == 1) == (n == bound)
                if n < bound:
                    assert Orbit(n + 1, a + 1) in survivors
                if n == bound and n > 1:
                    shorter = tuple(pair for pair in pairs if pair[1] < n)
                    assert len(infer(n, {"early": shorter}, 0).survivors) == n


@pytest.mark.parametrize("bound,sources,faults", [
    (0, {}, 0), (True, {}, 0), (3, {}, -1), (2, {}, False),
    (2, {"": ((0, 1),)}, 0), (2, {"a": ((2, 2),)}, 0),
    (2, {"a": ((False, 1),)}, 0), (2, {"a": ((0, -1),)}, 0),
])
def test_bad_inputs(bound, sources, faults):
    with pytest.raises(ValueError):
        infer(bound, sources, faults)


def test_direct_enumeration():
    assert [audit(n) for n in range(1, 5)] == [
        (8, 24), (32, 320), (256, 5376), (4096, 147456)
    ]
    assert six_state_oracle() == 120

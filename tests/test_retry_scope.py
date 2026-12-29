"""One skill can have several distinct applications with identical total usage."""
from itertools import product

import pytest

from playground.parallax.live.retry_scope import (
    COMPLETED, FAILED, PAIRS, PARTIAL, Outcome, assess_scope, check_scope,
)


def test_pairs_hold_the_stored_outcome_fixed(capsys):
    assert PAIRS["ÆLYSIA"] == ((Outcome("FAILED", 2),), (FAILED, FAILED))
    left, right = PAIRS["equal-count"]
    assert len(left) == len(right) == 2
    assert left[-1] == right[-1] == FAILED
    assert (left[0], right[0]) == (COMPLETED, PARTIAL)

    for name, status in [("ÆLYSIA", "FAILED"), ("equal-count", "PARTIAL")]:
        for history, expected in zip(PAIRS[name], ("COMPLETED", "PARTIAL")):
            assert assess_scope(history, COMPLETED) == (
                Outcome(status, 2), Outcome(expected, 3), Outcome("COMPLETED", 3)
            )
    check_scope()
    output = capsys.readouterr().out
    assert output.count("retry scope: ambiguous") == 2
    assert output.count("uninterrupted: PARTIAL | aggregate restore: COMPLETED") == 2


def test_retry_can_also_hide_a_success_without_using_another_search():
    # Same multiset. Reversing the order changes which application survives.
    retry = Outcome("FAILED", 0)
    first = assess_scope([COMPLETED, FAILED], retry)
    second = assess_scope([FAILED, COMPLETED], retry)
    assert first[0] == second[0] == Outcome("PARTIAL", 2)
    assert first[1] == Outcome("PARTIAL", 2)
    assert second[1] == first[2] == second[2] == Outcome("FAILED", 2)


def test_against_explicit_status_replacement():
    # Independent oracle: keep the list of applications, overwrite one slot.
    def expected(statuses):
        if all(s == "COMPLETED" for s in statuses):
            return "COMPLETED"
        if all(s == "FAILED" for s in statuses):
            return "FAILED"
        return "PARTIAL"

    for size in range(1, 5):
        for history in product((COMPLETED, FAILED, PARTIAL), repeat=size):
            for result, extra in product(("COMPLETED", "FAILED", "PARTIAL"), (0, 1)):
                stored, live, restored = assess_scope(history, Outcome(result, extra))
                statuses = [app.status for app in history]
                assert stored == Outcome(expected(statuses), size)
                statuses[-1] = result
                assert live == Outcome(expected(statuses), size + extra)
                assert restored == Outcome(result, size + extra)


def test_scope_requires_attempted_applications_and_measured_searches():
    with pytest.raises(ValueError):
        assess_scope([], COMPLETED)
    with pytest.raises(ValueError):
        Outcome("NOT_ATTEMPTED", 0)
    for invalid in (-1, True, 0.5, None):
        with pytest.raises(ValueError):
            Outcome("FAILED", invalid)

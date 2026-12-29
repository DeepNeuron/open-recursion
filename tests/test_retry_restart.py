"""Boundaries of the earlier aggregate + latest application checkpoint."""
import pytest

from playground.parallax.live.retry_restart import Checkpoint, check_restarts
from playground.parallax.live.retry_scope import COMPLETED, FAILED, PARTIAL, Outcome


def test_every_cut_and_every_prefix():
    # 3 initial statuses x 9^3 continuations x 2^3 restart schedules.
    # Aggregate-only control diverges, sometimes only at an intermediate step.
    assert check_restarts() == (17496, 2400, 480)


def test_retries_across_repeated_restores_and_new_work():
    state = Checkpoint(None, COMPLETED).advance("record", FAILED)
    for _ in range(20):
        state = Checkpoint.restore(state.dump())
        assert state == Checkpoint(COMPLETED, FAILED)
    for cost in range(1, 21):
        state = Checkpoint.restore(state.dump()).advance("retry", FAILED)
        assert state == Checkpoint(COMPLETED, Outcome("FAILED", cost + 1))
    state = state.advance("retry", Outcome("COMPLETED", 0))
    assert state.total() == Outcome("COMPLETED", 22)
    state = Checkpoint.restore(state.dump()).advance("record", FAILED)
    assert state == Checkpoint(Outcome("COMPLETED", 22), FAILED)
    state = Checkpoint.restore(state.dump()).advance("retry", COMPLETED)
    assert state.total() == Outcome("COMPLETED", 24)
    replaced = state.advance("replace", FAILED)
    assert Checkpoint.restore(replaced.dump()).advance("retry", COMPLETED).total() == Outcome(
        "COMPLETED", 2
    )


def test_unchanged_public_record_can_require_a_new_checkpoint():
    failure = Outcome("FAILED", 0)
    stale = Checkpoint(COMPLETED, failure)
    current = stale.advance("record", failure)
    assert stale.total() == current.total() == PARTIAL
    assert stale.latest == current.latest
    assert stale.dump() != current.dump()
    assert Checkpoint.restore(stale.dump()).advance("retry", COMPLETED).total() == Outcome(
        "COMPLETED", 2
    )
    assert Checkpoint.restore(current.dump()).advance("retry", COMPLETED).total() == Outcome(
        "PARTIAL", 2
    )


def test_retrying_an_older_application_needs_more_history():
    # Same count, same first (the target), same checkpoint. Only the middle differs.
    def summarize(history):
        state = Checkpoint(None, history[0])
        for application in history[1:]:
            state = state.advance("record", application)
        return state

    left = [FAILED, COMPLETED, COMPLETED]
    right = [FAILED, PARTIAL, COMPLETED]
    assert summarize(left).dump() == summarize(right).dump()
    # Change the first application's status and retain its previous search.
    left[0] = right[0] = Outcome("COMPLETED", 2)
    assert summarize(left).total() == Outcome("COMPLETED", 4)
    assert summarize(right).total() == Outcome("PARTIAL", 4)


def test_same_retry_payload_cannot_distinguish_redelivery_from_new_work():
    after = Checkpoint(None, FAILED).advance("retry", COMPLETED)
    again = Checkpoint.restore(after.dump()).advance("retry", COMPLETED)
    assert after.total() == Outcome("COMPLETED", 2)
    assert again.total() == Outcome("COMPLETED", 3)


def test_missing_earlier_field_is_not_an_explicit_empty_prefix():
    with pytest.raises(KeyError):
        Checkpoint.restore('{"latest":{"status":"FAILED","searches":1}}')
    with pytest.raises(ValueError):
        Checkpoint(None, FAILED).advance("retry-first", COMPLETED)

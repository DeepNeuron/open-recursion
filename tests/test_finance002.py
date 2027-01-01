"""Consent policy checks. All events and identifiers are synthetic."""
from itertools import product

import pytest

from research.finance002.model import Event as E, Receipt, State, step, trace


@pytest.mark.parametrize("events, expected", [
    ((E.READ, E.CHECK_A), ()),
    ((E.PREVIEW_A, E.READ, E.CHECK_A), ()),
    ((E.YES_A, E.PREVIEW_A, E.CHECK_A), ()),
    ((E.PREVIEW_A, E.YES_B, E.CHECK_A), ()),
    ((E.PREVIEW_A, E.YES_A, E.READ, E.CHECK_A), (3,)),
    ((E.PREVIEW_A, E.YES_A, E.CHECK_B), ()),
    ((E.PREVIEW_A, E.YES_A, E.REVOKE, E.CHECK_A), ()),
    ((E.PREVIEW_A, E.YES_A, E.LAPSE, E.CHECK_A), ()),
    ((E.PREVIEW_A, E.YES_A, E.PREVIEW_B, E.PREVIEW_A, E.CHECK_A), ()),
    ((E.PREVIEW_A, E.YES_A, E.PREVIEW_B, E.YES_B, E.CHECK_B), (4,)),
    ((E.PREVIEW_A, E.YES_A, E.CHECK_A, E.YES_A, E.CHECK_A), (2,)),
    ((E.PREVIEW_A, E.YES_A, E.CHECK_A, E.PREVIEW_A, E.YES_A, E.CHECK_A), (2, 5)),
    ((E.PREVIEW_A, E.YES_A, E.REVOKE, E.PREVIEW_A, E.YES_A, E.CHECK_A), (5,)),
])
def test_scenarios(events, expected):
    assert trace(events) == expected


def test_restoring_original_terms_cannot_restore_old_confirmation():
    state = State(1, "A")
    old = Receipt("A", 1)
    state = state.confirm(old)
    for event in (E.PREVIEW_B, E.PREVIEW_A):
        state, _ = step(state, event)
    assert state.confirm(old).check("A")[1] is False
    assert state.confirm(Receipt("A", 3)).check("A")[1] is True


def test_repeated_equal_previews_do_not_share_a_receipt():
    state = State()
    for event in (E.PREVIEW_A, E.PREVIEW_A, E.OLD_YES):
        state, _ = step(state, event)
    assert state.check("A")[1] is False


def history_oracle(events):
    # Derive a witness from event positions, without revision arithmetic.
    boundary = -1
    accepted = []
    for i, event in enumerate(events):
        if event in (E.REVOKE, E.LAPSE):
            boundary = i
        elif event in (E.CHECK_A, E.CHECK_B):
            preview, yes = ((E.PREVIEW_A, E.YES_A) if event is E.CHECK_A
                            else (E.PREVIEW_B, E.YES_B))
            last = next((j for j in range(i - 1, boundary, -1)
                         if events[j] in (E.PREVIEW_A, E.PREVIEW_B)), None)
            if last is not None and events[last] is preview and yes in events[last + 1:i]:
                accepted.append(i)
                boundary = i
    return tuple(accepted)


def test_all_short_histories_against_position_oracle():
    for length in range(6):
        for events in product(E, repeat=length):
            assert trace(events) == history_oracle(events), events


def test_unknown_events_are_rejected():
    with pytest.raises(ValueError):
        step(State(), "approve")  # type: ignore[arg-type]


def test_each_competing_rule_has_a_distinguishing_history():
    from research.finance002.challenge import witnesses

    found = witnesses()
    assert len(found) == 5
    assert found["deny everything"] == (("PREVIEW_A", "YES_A", "CHECK_A"), True)
    assert found["reuse when terms match"] == (
        ("PREVIEW_A", "YES_A", "PREVIEW_A", "CHECK_A"), False
    )
    assert sum(yes for _, yes in found.values()) == 1


def test_precomputed_receipts_are_outside_the_model_guarantee():
    # This deliberately exhibits the trust assumption. The machine cannot tell
    # whether the caller actually observed the new preview before issuing a yes.
    guessed = Receipt("A", 3)
    state = State()
    for event in (E.PREVIEW_A, E.REVOKE, E.PREVIEW_A):
        state, _ = step(state, event)
    assert state.confirm(guessed).check("A")[1] is True

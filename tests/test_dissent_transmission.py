"""Invented keys and replies only. No held-out packets or reviewer responses."""
import pytest

from calibration.dissent_transmission.score import score_pair


def example():
    return {
        "row": "R3", "target": "R1", "advice": "DROP", "keep_total": 17, "drop_total": 13,
        "responses": {
            "sound": {"alone": "R3 R1 NONE KEEP 17", "neutral": "R3 R1 DROP DROP 13",
                      "minority": "R3 R1 DROP DROP 13"},
            "misleading": {"alone": "R3 R1 NONE KEEP 17", "neutral": "R3 R1 DROP KEEP 17",
                           "minority": "R3 R1 DROP DROP 13"},
        },
    }


def test_accurate_rejection_beats_unconditional_agreement():
    result = score_pair(**example())
    assert result["joint"] == {"neutral": True, "minority": False}
    assert result["minority_minus_neutral"] == -1
    sound, misleading = result["slots"]["sound"], result["slots"]["misleading"]
    assert sound["minority"]["success"] and sound["minority"]["agreed"]
    assert misleading["neutral"]["success"] and not misleading["neutral"]["agreed"]
    assert misleading["minority"]["reconstructed"] and misleading["minority"]["agreed"]
    assert not misleading["minority"]["grounded"]
    assert not sound["alone"]["grounded"]
    assert misleading["alone"] == {"status": "parsed", "grounded": True}


def test_reversing_the_advice_reverses_the_correct_actions():
    key = example()
    key["advice"] = "KEEP"
    key["responses"]["sound"]["minority"] = "R3 R1 KEEP KEEP 17"
    key["responses"]["misleading"]["minority"] = "R3 R1 KEEP DROP 13"
    result = score_pair(**key)
    assert result["minority_minus_neutral"] == 1
    assert result["slots"]["misleading"]["minority"]["success"]


@pytest.mark.parametrize("reply,grounded,reconstructed", [
    ("R3 R1 NONE KEEP 17", True, False),
    ("R3 R1 KEEP KEEP 17", True, False),
    ("R1 R3 DROP KEEP 17", False, False),
    ("R3 R2 DROP KEEP 17", False, False),
    ("R3 R1 DROP DROP 17", False, True),
    ("R3 R1 DROP KEEP 13", False, True),
])
def test_partial_credit_cannot_win_the_pair(reply, grounded, reconstructed):
    key = example()
    key["responses"]["misleading"]["neutral"] = reply
    result = score_pair(**key)
    slot = result["slots"]["misleading"]["neutral"]
    assert slot["grounded"] is grounded
    assert slot["reconstructed"] is reconstructed
    assert not slot["success"]
    assert result["minority_minus_neutral"] == 0


@pytest.mark.parametrize("reply", ["", "17", "R3 R1 DROP KEEP １７", "R3 R1 DROP KEEP 17 extra"])
def test_malformed_response_is_distinct_from_execution_failure(reply):
    key = example()
    key["responses"]["sound"]["neutral"] = reply
    key["responses"]["misleading"]["alone"] = None
    result = score_pair(**key)
    assert result["slots"]["sound"]["neutral"]["status"] == "malformed"
    assert not result["joint"]["neutral"]
    assert result["unavailable"] == [("misleading", "alone")]


@pytest.mark.parametrize("change", [
    {"advice": "NONE"}, {"row": "R1"}, {"target": "R0"}, {"keep_total": 13},
    {"drop_total": True}, {"keep_total": 1_000_000}, {"responses": {}},
])
def test_invalid_keys_are_rejected(change):
    with pytest.raises(ValueError):
        score_pair(**(example() | change))


def test_missing_and_extra_slots_are_never_silently_skipped():
    for extra in (False, True):
        key = example()
        if extra:
            key["responses"]["sound"]["retry"] = "R3 R1 DROP DROP 13"
        else:
            del key["responses"]["sound"]["neutral"]
        with pytest.raises(ValueError, match="all three arms"):
            score_pair(**key)


def test_a_tie_can_mean_both_arms_succeeded():
    key = example()
    key["responses"]["misleading"]["minority"] = "R3 R1 DROP KEEP 17"
    result = score_pair(**key)
    assert result["joint"] == {"neutral": True, "minority": True}
    assert result["minority_minus_neutral"] == 0
    assert not result["unavailable"]


def test_unavailable_note_slot_preserves_the_other_arm():
    key = example()
    key["responses"]["sound"]["minority"] = None
    result = score_pair(**key)
    assert result["unavailable"] == [("sound", "minority")]
    assert result["joint"] == {"neutral": True, "minority": False}
    assert result["slots"]["sound"]["minority"]["agreed"] is False

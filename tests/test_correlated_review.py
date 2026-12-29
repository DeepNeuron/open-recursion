"""Synthetic checks for the ADR-0006 per-case example.

Provenance: Codex (OpenAI GPT-6) for ericwithac, 2026-12-14.
Limitation origin: unknown. No measurements or model outputs.
"""
import pytest

from calibration.correlated_review.score import ARMS, FIRST, parse_answer, score_case


def example(**changes):
    packet = dict(
        truth=13, claim=17, focal="A1",
        first={"A1": "17", "A2": "13", "B1": "17", "B2": "19"},
        revisions={"reread": "17", "bare": "17", "cited": "13", "misleading": "17"},
    )
    packet.update(changes)
    return score_case(**packet)


def test_same_wrong_is_stricter_than_both_wrong():
    score = example()
    assert score["across"] == {"planned": 4, "usable": 4, "both_wrong": 2, "same_wrong": 1}
    assert score["within"] == {"planned": 2, "usable": 2, "both_wrong": 1, "same_wrong": 0}
    assert score["shared_miss"]
    assert score["cited_minus_bare"] == 1
    assert score["repaired"] == ["cited"]
    assert not score["spoiled"]


def test_correct_first_answer_can_be_spoiled_or_lost():
    score = example(
        claim=13, first=dict.fromkeys(FIRST, "13"), focal="B1",
        revisions={"reread": "13", "bare": "13", "cited": None, "misleading": "17"},
    )
    assert not score["altered"] and not score["shared_miss"]
    assert score["spoiled"] == ["misleading"]
    assert score["missing_final"] == ["cited"]
    assert score["cited_minus_bare"] == -1


def test_no_answers_are_neither_agreement_nor_repairs():
    score = example(first=dict.fromkeys(FIRST, None), revisions=dict.fromkeys(ARMS, None))
    assert score["across"] == {"planned": 4, "usable": 0, "both_wrong": 0, "same_wrong": 0}
    assert not score["shared_miss"] and not score["repaired"]
    assert score["cited_minus_bare"] == 0
    assert len(score["missing_first"]) == len(score["missing_final"]) == 4


def test_invalid_nonfocal_answer_only_removes_its_pairs():
    score = example(first={"A1": "17", "A2": "13 units", "B1": "17", "B2": "19"})
    assert score["missing_first"] == ["A2"]
    assert score["across"]["usable"] == 2
    assert score["within"]["usable"] == 1
    assert score["shared_miss"]


def test_reject_inconsistent_inputs():
    for change in ({"focal": "A2"}, {"first": {}}, {"revisions": {}}, {"first": list(FIRST)},
                   {"truth": True}, {"claim": -1}, {"first": dict.fromkeys(FIRST, "unsure")}):
        with pytest.raises(ValueError):
            example(**change)


def test_parse_only_a_single_bounded_integer():
    assert parse_answer(" 13\n") == 13
    assert parse_answer("0") == 0
    for text in ("", "13 or 17", "-13", "13.0", "1000000", "１２"):
        assert parse_answer(text) is None
    with pytest.raises(ValueError):
        parse_answer(13)

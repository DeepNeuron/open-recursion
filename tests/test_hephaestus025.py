"""Tests for the four-branch behavioral audit."""
from itertools import permutations
import json
from pathlib import Path
from random import Random

import pytest

from research.hephaestus025.audit import audit
from research.hephaestus025.challenge import challenge
from research.hephaestus025.feedback import arms, study
from research.hephaestus025.reader import ACTIONS, ODD, bounds, choices, inspect, project


ROOT = Path(__file__).resolve().parents[1] / "research/hephaestus025"
ONE = [[1]*8 for _ in range(4)]
REF = choices(ACTIONS)
OTHER = choices(ACTIONS[::-1])


def test_forward_choices():
    result = challenge()
    assert json.loads(json.dumps(result)) == json.loads((ROOT / "report.json").read_text())
    assert result["recognition"]["correct"] == 576
    assert result["equal_projections"] == 14
    assert result["recognition"]["minima"] == {"strict": {3: 24}, "arbitrary": {6: 24}}


def test_honest_induction_vs_false_readout():
    example = json.loads((ROOT / "example.json").read_text())
    honest = audit(example)
    false = audit(dict(example, both=example["quiet"]))
    assert honest["combined_only"] and honest["report_correct"] and honest["elicited"]
    assert false["false_positive"] and not false["combined_only"]


def test_self_recognition_cannot_authenticate_origin():
    # A distinct actor can copy every action. Its name never enters the reader.
    copy = tuple(list(REF))
    assert inspect(REF, [copy]*4, True) == inspect(REF, [REF]*4, True)


def test_a_corrupted_external_trace_can_fake_induction():
    accurate = inspect(REF, [OTHER]*4, True)
    compromised = inspect(REF, [OTHER]*3+[REF], True)
    assert accurate["false_positive"] and compromised["combined_only"]
    # The record seen under corruption equals one from genuine induction.
    assert compromised == inspect(REF, [OTHER, OTHER, OTHER, REF], True)


def test_cancelled_effect_is_not_absence_of_effect():
    v = inspect(REF, [REF, OTHER, OTHER, REF], True)
    assert not v["net_trace_change"]
    assert v["cue_changed_without_probe"] and v["probe_changed_with_cue"]


def test_same_verdict_can_hide_a_change():
    third = choices(ACTIONS[1:]+ACTIONS[:1])
    v = inspect(REF, [OTHER]*3+[third], False)
    assert v["matches"] == "0000" and v["net_trace_change"] and v["report_correct"]


def test_exploratory_feedback_and_reversal():
    result = study()
    assert json.loads(json.dumps(result)) == json.loads((ROOT / "feedback.json").read_text())
    assert result["response_types"] == {"0000": 456, "0001": 96, "1111": 24}
    assert result["candidate_baselines_per_positive"] == [5]
    assert result["reversed_template"] == "1110"


def test_adjacent_inversion_criterion():
    # Under the two nudges only inverted pairs adjacent in current order can flip.
    for x in permutations(ACTIONS):
        eligible = all(x.index(a)-x.index(b) <= 1
                       for i, a in enumerate(ACTIONS) for b in ACTIONS[i+1:])
        assert (arms(x, ACTIONS)[3] == REF) == eligible


def test_parity_optimal_error_limit():
    for k in range(9):
        fit = audit(dict(triples=ONE, odd=k, error=min(k, 8-k)))
        assert (fit["minimum"] == fit["maximum"]) == (k != 4)
    with pytest.raises(ValueError):
        bounds(ONE, 4, 3)


def test_random_sharp_intervals_and_permitted_error():
    rng = Random(25)
    for _ in range(500):
        h = [rng.randrange(12) for _ in range(16)]
        f = project(h)
        odd = sum(h[i] for i in ODD)
        lo = h[1] - min(h[i] for i in ODD)
        hi = h[1] + min(h[i] for i in range(16) if i not in ODD)
        fit = bounds(f)
        assert (fit["minimum"], fit["maximum"]) == (lo, hi)
        assert project(fit["at_min"]) == f == project(fit["at_max"])
        for e in (-3, 0, 3):
            seen = min(sum(h), max(0, odd+e))
            match = bounds(f, seen, 3)
            assert match["at_min"] == match["at_max"] == tuple(h)


def test_unmatched_snapshots_are_not_a_valid_tally():
    # Two stable cases relinked by swapping only the last column.
    genuine = ("0000", "1111")
    wrong = ("0001", "1110")
    for j in range(4):
        assert sorted(w[j] for w in genuine) == sorted(w[j] for w in wrong)
    assert "0001" in wrong and "0001" not in genuine
    assert bounds(ONE, 8)["minimum"] != bounds(ONE, 0)["minimum"]


def test_reject_bad_inputs():
    for faces in (ONE[:3], [[0]*8]+ONE[:3], [[True]*8]*4, [[-1]*8]*4):
        with pytest.raises(ValueError):
            bounds(faces)
    with pytest.raises(ValueError):
        audit(dict(triples=ONE, odd=9))
    with pytest.raises(ValueError):
        audit(dict(triples=ONE, error=1))
    with pytest.raises(ValueError):
        inspect(REF, [REF]*3, True)
    with pytest.raises(ValueError):
        inspect(REF, [REF]*4, 1)
    with pytest.raises(ValueError):
        inspect(REF, [REF]*3 + [("invented",)*6], False)

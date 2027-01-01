"""The hidden clock, changing phase, and limits of causal attribution."""

import json
from pathlib import Path

import pytest

from research.anabasis021 import reader, replay


def test_registered_panel():
    report = replay.replay()
    assert json.dumps(report, sort_keys=True, indent=2) + "\n" == (
        Path(replay.__file__).with_name("report.json").read_text()
    )
    assert report["contrasts"] > 0
    selected = report["totals"]["selected"]
    assert selected["clock_only"] > 0
    assert selected["age_explains_contradiction"] > 0
    full = report["complete_aligned_subset"]["selected"]
    assert full["path_known"] == full["clock_known"] == full["cases"]


def test_a_delay_can_reverse_the_site_only_verdict():
    aligned = {k: "IX"[k[1] % 2] for k in replay.SYNC}
    assert reader.infer(aligned, "I") == {("age", 2, "IXIX"), ("external", 2, "XIXI")}
    assert reader.select(aligned) == ("I", 0, 1)
    watched = "IXIX"
    assert replay.contradicts("I", watched)
    for reply, label, effect in [("I", "age", False), ("X", "external", True)]:
        candidates = reader.infer(aligned | {reader.select(aligned): reply}, "I")
        assert {s for s, _, _ in candidates} == {label}
        assert reader.effects(candidates, watched) == {effect}


def test_clock_can_be_known_before_future_or_period():
    aligned = {("I", 0, 0): "I", ("I", 1, 1): "X"}
    candidates = reader.infer(aligned | {reader.select(aligned): "I"}, "I")
    assert {s for s, _, _ in candidates} == {"age"}
    assert {p for _, p, _ in candidates} == {2, 3}
    assert len({path for _, _, path in candidates}) > 1
    assert reader.effects(candidates, "IXIX") == {False, True}


def test_no_contrast_is_not_evidence_of_stationarity():
    record = {("I", 0, 0): "X"}
    assert reader.select(record) is None
    assert {s for s, _, _ in reader.infer(record, "I")} == {"static", "age", "external"}


def test_out_of_class_schedule_rejects_instead_of_certifying():
    # A period-four schedule is incompatible with periods one through three.
    outside = {("I", i, i): y for i, y in enumerate("IIIX")}
    answers = reader.infer(outside, "I")
    assert not answers and not reader.effects(answers, "IIII")


def test_reset_sensitive_environment_can_imitate_episode_age():
    # An external beacon learns the start tick, violating clock exclusivity.
    def beacon(tick, reset):
        return "IX"[(tick - reset) % 2]

    archive = {(x, a, t): beacon(t, t-a) for x, a, t in replay.SYNC + replay.LATE}
    emitted = "".join(beacon(t, 11) for t in range(11, 15))
    assert reader.infer(archive, "X") == {("age", 2, emitted)}


def test_no_post_outcomes_or_bad_clocks_in_selection():
    with pytest.raises(ValueError):
        reader.select({("X", 0, 1): "I"})
    with pytest.raises(ValueError):
        reader.infer({("I", 2, 1): "X"}, "I")
    with pytest.raises(ValueError):
        reader.effects(frozenset(), "I")

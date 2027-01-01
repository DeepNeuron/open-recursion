"""Whole histories, transport assumptions and their failure modes."""

import json
from pathlib import Path

import pytest

from research.anabasis020 import replay
from research.anabasis020.reader import infer


def test_registered_panel():
    report = replay.replay()
    assert json.dumps(report, indent=2, sort_keys=True) + "\n" == (
        Path(replay.__file__).with_name("report.json").read_text()
    )
    free, pulse, invalid = (report["totals"][k] for k in ("free", "pulse", "invalid_pulse"))
    assert free["joint_only"] > 0 and free["archive_gain"] > 0
    assert pulse["transport_gain"] > 0 and pulse["joint_only"] == 0
    assert invalid["wrong_singleton"] > 0 and invalid["wrong_verdict"] > 0


def test_joint_contradiction_with_pointwise_witnesses():
    answer = infer("I", {}, "JIXX")
    assert "JIXX" not in answer.paths and 0 not in answer.masks
    assert {"JIJI", "XXXX"} <= answer.paths
    assert {3, 12} <= answer.masks
    assert all(any(not (m & bit) for m in answer.masks) for bit in (1, 2, 4, 8))


def test_one_old_edge_can_force_a_whole_future():
    assert infer("I", {"I": "I"}, "JIXX").paths == {"IIII"}
    # A different old observation instead fixes a divergence and a reunion.
    record = {"I": "X", "X": "X"}
    assert infer("I", record, "JIXX").masks == {3}
    assert infer("I", record, "JIXX").paths == {"XXXX"}


def test_pulse_borrows_only_the_tail():
    record = {}
    assert infer("I", record, "JIXX", pulse=True).paths == {"XXXX"}
    assert record == {}
    assert infer("I", {}, "JJJJ", pulse=True).masks >= {0, 15}
    assert not infer("I", {"I": "I"}, "JIXX", pulse=True).paths
    assert not infer("I", {}, "JJXX", pulse=True).masks


def test_hidden_persistent_change_can_masquerade_as_no_effect():
    # Real natural law I -> I. Monitored law alternates I and J.
    seen = "JIJI"
    assert {"IIII", seen} <= infer("I", {}, seen).paths
    assert infer("I", {}, seen, pulse=True).masks == {0}
    assert not infer("I", {"I": "I"}, seen, pulse=True).paths


def test_missing_state_information_can_defeat_attribution():
    # The same visible I is two different states under a hidden clock.
    clock = {("I", 0): "J", ("J", 1): "I", ("I", 2): "X", ("X", 3): "X"}
    site, seen = "I", ""
    for t in range(4):
        site = clock[site, t]
        seen += site
    assert 0 not in infer("I", {}, seen).masks


@pytest.mark.parametrize("args", [("", {}, "X"), ("I", {"I": "A"}, "X"), ("J", {}, "")])
def test_malformed_input(args):
    with pytest.raises(ValueError):
        infer(*args)

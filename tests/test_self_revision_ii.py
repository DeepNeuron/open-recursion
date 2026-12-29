import json
from pathlib import Path

import pytest

from research.parallax.self_revision_ii import audit, survival as s


def test_every_family_and_signed_form():
    assert audit.check_all(s) == 1_048_950
    assert json.loads(json.dumps(s.report())) == json.loads(
        Path(s.__file__).with_name("report.json").read_text())
    assert sum(cell["families"] for cell in s.census()) == 12_950


def test_four_kinds_of_prediction():
    true, readable, both = s.members(s.PAIRED)
    assert all(all(s.change(w)) for w in s.PAIRED)
    assert (1, 1, 1, 1) in both
    assert (1, -1, 0, 0) in true - readable
    assert (1, 1, 0, 0) in readable - true
    assert (0, 0, 1, -1) not in true | readable
    assert s.dimensions(s.PAIRED) == (2, 2, 1)
    assert both == {(k, k, k, k) for k in (-1, 0, 1)}


def test_calibration_cost_and_ties():
    assert s.search(s.PAIRED, False) == (1, ("C", "D"))
    assert s.search(s.PAIRED, True) == (2, ("A", "B", "C", "D"))
    assert audit.panels(False) == ["C", "D"]
    assert audit.panels(True) == ["AC", "AD", "BC", "BD"]
    for channel, branches in s.report()["paired"]["after_each_probe"].items():
        expected = (2, 3, 2) if channel in "AB" else (3, 3, 2)
        assert branches == [expected, expected]


def test_false_certainty_and_future_stream():
    controls = s.report()["controls"]
    assert controls["same_future_slot_one_A_minus_B"] == [1, -1]
    assert controls["omit_CD_swap"] == (3, 3, 2)
    assert controls["C_minus_D_errors_without_and_with_CD_swap"] == [0, 4]
    assert controls["known_identity"] == (3, 4, 3)
    assert controls["balanced_pair_totals"] == (2, 2, 2)


def test_dimension_can_hide_a_changed_prediction():
    extra = (12, 11, 19, 21)
    assert s.dimensions(s.PAIRED, extra) == (1, 2, 1)
    for p in s.PAIRED:
        assert s.dot((1, 1, 1, 1), s.change(p, extra)) == 1
        assert s.dot((2, 2, 3, 3), s.change(p, extra)) == 0


def test_zero_change_and_empty_evidence():
    assert s.dimensions((s.IDS,), s.OLD) == (4, 4, 4)
    with pytest.raises(ValueError):
        s.dimensions(())

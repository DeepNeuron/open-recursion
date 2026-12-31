"""Registered cases plus adversarial checks on the evidence boundary."""
from itertools import permutations, product
import json
from fractions import Fraction
from pathlib import Path

import pytest

from research.anabasis013 import bench, calibration, reader as r, replay


def test_calibration_and_fixed_panel():
    assert json.loads(json.dumps(calibration.run())) == json.loads(
        (replay.HERE / "frozen.json").read_bytes())
    results = replay.run()
    assert json.loads(json.dumps(results)) == json.loads(
        (replay.HERE / "report.json").read_bytes())
    for record in results.values():
        assert record["failures"] == []
        assert record["counts"]["preserved"] == 100
        assert record["counts"]["outside_errors"] == 12
    union = results["union"]
    assert union["counts"]["reopened"] == union["counts"]["old_wrong"] == 69
    assert union["costs"] == {0: 74, 1: 66, 2: 60}
    assert results["parity"]["costs"] == {0: 200}


def test_no_rule_decision_before_joint_pulse():
    data = ((0, 0), (1, 1), (2, 1), (4, 0))
    assert not r.compatible(r.atoms(3), data)
    for obs in permutations(data):
        old, first, last, q = r.learn(3, obs, lambda x: int(x == 3))
        assert not old and q == 3 and set(first) == {(0, 1, 1, 0), (0, 1, 1, 1)}
        assert set(last) == {(0, 1, 1, 1)}
        assert r.probabilities(first, Fraction(1, 4))[(0, 1, 1, 1)] == Fraction(1, 4)


def test_compression_loses_revisable_distinctions():
    # No past links versus A -> B. Both old answers are B.
    a = ((1, 0), (2, 1), (4, 0))
    b = ((3, 1), (2, 1), (4, 0))
    for obs in (a, b):
        assert replay.decode(r.compatible(r.atoms(3), obs)) == {2}
    union = r.language(3, replay.frozen()["union"])
    assert replay.decode(r.compatible(union, a)) == {2}
    assert replay.decode(r.compatible(union, b)) == {2, 3}


def test_all_zero_preserving_three_slot_rivals():
    # Arbitrary tables agreeing through arity two differ only on the triple.
    for table in replay.frozen().values():
        word, = [w for w in r.language(3, table) if r.contributors(3, w) == 7]
        partial = tuple(enumerate(word[:7]))
        survivors = r.compatible(product(range(2), repeat=8), partial)
        assert {w[7] for w in survivors} == {0, 1}
        assert len(survivors) == 2
        assert not r.compatible(r.language(3, table), (*partial, (7, 1-word[7])))


def test_refuse_impossible_and_indeterminate_repair():
    with pytest.raises(ValueError, match="no binary"):
        r.learn(3, ((0, 0), (1, 1), (2, 1), (4, 1)), None)
    with pytest.raises(ValueError, match="no single"):
        r.learn(3, ((0, 1),), None)
    with pytest.raises(ValueError, match="outside"):
        list(r.revisit(3, replay.frozen()["union"], ((1, 0), (1, 1)), None))


def test_duplicate_reachable_masks_are_counted_with_multiplicity():
    worlds = list(bench.worlds())
    assert len(worlds) == 200 and len(set(worlds)) == 152
    assert worlds.count(((7, 6, 4), 0)) == 2


def test_frozen_digest(monkeypatch, tmp_path):
    monkeypatch.setattr(replay, "HERE", Path(tmp_path))
    (tmp_path / "frozen.json").write_text("{}")
    with pytest.raises(ValueError, match="changed"):
        replay.frozen()

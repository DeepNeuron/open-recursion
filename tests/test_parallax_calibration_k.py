"""PARALLAX V, finite experiments only."""
from fractions import Fraction
import json
from pathlib import Path
import pytest

from research.parallax.calibration_k import bounds as b, oracle
from research.parallax.evaluator import compatible as prior

LEVEL = Fraction(1, 20)


def test_registered_grids_and_selection_attack():
    summary = oracle.summary()
    assert summary == json.loads(Path(oracle.__file__).with_name('counts.json').read_text())
    assert summary['controls']['selection_dependent_misses'] == 252
    assert summary['controls']['fixed_misses'] == 1


def test_deterministic_extremes():
    assert b.interval(0, 0, 0) == (0, 0)
    assert b.interval(8, 0, 0) == (0, 8)
    assert b.interval(8, 8, 3) == (3, 3)
    assert b.interval(8, 8, 3, 8) == (0, 8)
    assert b.interval(8, 6, 2, 1) == (1, 5)


def test_confidence_is_conditional():
    assert b.interval(100, 25, 0) == (0, 75)
    assert b.upper(100, 25, 0, alpha=LEVEL) == 9
    assert b.upper(100, 25, 0, 1, alpha=LEVEL) == 15
    assert b.upper(20, 0, 0, alpha=LEVEL) == 20
    assert b.upper(20, 20, 4, 1, alpha=LEVEL) == 5
    # At exact equality the candidate is rejected.
    assert b.upper(4, 1, 0, alpha=Fraction(1, 4)) == 2


def test_same_panel_as_evaluator_study():
    # Two observed agreements per pair until only one pair remains unseen.
    k = b.interval(8, 6, 0)[1]
    loose = prior.compatible('00110011', '????????', k)
    direct = prior.compatible('00110011', '001100??', k)
    assert loose['possible_counts'] == [0, 1, 2]
    assert direct['possible_counts'] == [0, 1]


def test_invalid_inputs():
    for inputs in [(2, 3, 0, 0), (2, 1, 2, 0), (2, 1, 0, 2),
                   (0, 0, 0, -1), (True, 0, 0, 0), (2, 1, 0.5, 0)]:
        with pytest.raises(ValueError):
            b.interval(*inputs)
    for alpha in (0.05, Fraction(0), Fraction(1)):
        with pytest.raises(ValueError):
            b.upper(5, 4, 0, alpha=alpha)

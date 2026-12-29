"""Attacks on the scope and implementation of ANABASIS-001."""
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest

from research.anabasis001 import oracle, panel


def test_first_report_and_registered_thresholds():
    result = panel.report()
    assert result == json.loads(Path(panel.__file__).with_name("report.json").read_text())
    matched = result["matched"]
    assert matched["histories"] == matched["responsive"] == 2047
    assert matched["disagreements"] == 0 and matched["response_mse"] == "0"
    assert result["future_matches"] == matched["distinct_pairs"] == 66
    assert result["comparisons"] == 66**2
    assert result["errors"]["current"]["false_matches"] > 0
    assert result["errors"]["paired"] == {"false_matches": 0, "false_splits": 0}


def test_cross_products_and_single_mutant():
    rows = list(panel.comparisons())
    assert oracle.check(rows) == 4356
    # Swap the very last predicted cell. Aggregate or prefix checks can miss this.
    rows[-1][3]["paired"] = False
    with pytest.raises(ValueError):
        oracle.check(rows)
    with pytest.raises(ValueError):
        oracle.check(rows[:-1])


def test_same_present_different_next_and_nontrivial_order_collapse():
    assert panel.replay(()) == panel.stream((1, 0)) == Q(1, 2)
    assert panel.fork(panel.replay, ()) == (Q(1, 3), Q(2, 3))
    assert panel.fork(panel.stream, (1, 0)) == (Q(2, 5), Q(3, 5))
    assert panel.profile(panel.stream, (1, 0)) == panel.profile(panel.replay, (0, 1))


def test_quantization_can_merge_and_finite_window_can_hide():
    a = panel.profile(panel.replay, (0, 1) * 4)
    b = panel.profile(panel.stream, (1, 0) * 5)
    assert a.features()["tenths"] == b.features()["tenths"]
    assert a.probes != b.probes and a.future != b.future
    assert panel.fork(panel.window, (0,) * 10) == panel.fork(panel.stream, (0,) * 10)
    assert panel.window((0,) * 12) == Q(1, 13) != panel.stream((0,) * 12)
    assert oracle.tenth(1, 4) == 2 and oracle.tenth(3, 4) == 8


def test_all_distances_against_uniform_suffix_moments():
    # For m fair bits, W = number of ones has mean m/2 and variance m/4.
    # A forecast difference has the form intercept + slope * W.
    states = [(k, n) for n in range(11) for k in range(n + 1)]
    for i, j, _, _, distances in panel.comparisons():
        a, n = states[i]
        b, t = states[j]
        for m, measured in zip((0, 1, 3), distances, strict=True):
            x, y = Q(1, n + m + 2), Q(1, t + m + 2)
            center = (a + 1 + Q(m, 2)) * x - (b + 1 + Q(m, 2)) * y
            assert measured == center**2 + Q(m, 4) * (x - y)**2


def test_ties_are_averaged_only_over_minimizers():
    rows = [(1, 3, Q(1, 2)), (1, 2, Q(1, 3)), (2, 4, Q(1))]
    assert panel.nearest(rows, 0) == panel.nearest(rows[::-1], 0) == Q(5, 12)
    assert panel.nearest(rows, 1) == Q(1, 3)

"""Stress tests for the missing self-observation history."""
from itertools import combinations
from pathlib import Path
import json

import pytest

from research.hephaestus026.audit import attacks
from research.hephaestus026.interpolate import panels, predict
from research.hephaestus026.machines import START, exposed, lock, machine, run
from research.hephaestus026.recover import Inconsistent, decode, describe, order


ROOT = Path(__file__).resolve().parents[1] / "research/hephaestus026"


def test_lock():
    assert json.loads(json.dumps(lock())) == json.loads((ROOT / "lock.json").read_text())


def test_basis_cover():
    bases = [set(ids) for ids, _, _ in panels()]
    for triple in combinations(range(1, 32), 3):
        assert any(b.isdisjoint(triple) for b in bases)


def test_chronological():
    for seed in range(64):
        r = exposed(seed)
        truth = run(machine(seed), 0)
        assert decode(r) == ([truth]+r, [])
        assert predict(r) == truth


def test_same_day_different_conclusions():
    rows = exposed(0)
    fit, _ = decode(rows)
    info = describe(START, fit[0], fit[-1])
    assert info["natural"][1] == 2
    assert info["exposure"][1] == -3
    assert info["observed"][1] == -1


def test_joint_budget_across_columns():
    rows = [START]*31
    for i in range(4):
        c = list(START)
        j = (i+1) % 4
        c[i] += 2
        c[j] -= 2
        rows[i] = c
    with pytest.raises(Inconsistent):
        decode(rows)
    with pytest.raises(ValueError):
        predict(rows)


def test_sharp_attack_and_misspecification():
    witness = attacks()
    assert witness["distances"] == [4, 3]
    assert witness["cubic_suspects"] == [8, 16, 24]
    assert witness["cancellation"]["observed"] == (0, 0, 0, 0)


def test_order_does_not_require_a_tie_break():
    assert order((68, 68, 63, 57))[0] == 0
    assert order((68, 68, 63, 57)) != order(START)


def test_most_extreme_faults():
    rows = exposed(2)
    altered = rows.copy()
    for s in (1, 3, 31):
        altered[s-1] = (256, 0, 0, 0)
    assert decode(altered) == ([run(machine(2), 0)]+rows, [1, 3, 31])
    assert predict(altered) == run(machine(2), 0)


def test_bad_quiet_extrapolation():
    # The linear fit on the exposed points would require a negative
    # count at zero. A mathematically fitting surface is insufficient.
    rows = [(k-1, 257-k, 0, 0) for k in (s.bit_count() for s in range(1, 32))]
    with pytest.raises(Inconsistent):
        decode(rows)
    with pytest.raises(ValueError):
        predict(rows)


@pytest.mark.parametrize("bad", [(True, 255, 0, 0), (257, -1, 0, 0), (0,)*4, (256,)])
def test_invalid_counts(bad):
    with pytest.raises(ValueError):
        decode([START]*30+[bad])


def test_missing_label():
    with pytest.raises(ValueError):
        decode([START]*30)


def test_unavoidable_and_persistent_sensitivity():
    from research.hephaestus026.recover import diagnose
    from research.hephaestus026.sensitivity import run as sensitivity_run
    result = diagnose(START, exposed(0))
    assert result["minimum_changed_schedules"] == 26
    assert result["persistent_shift_sensitivity"] == dict(to_erase_natural=3,
                                                          to_erase_exposure=6)
    expected = json.loads((ROOT / "sensitivity.json").read_text())
    assert json.loads(json.dumps(sensitivity_run())) == expected


def test_inconsistent_archive_still_certifies_effect():
    from research.hephaestus026.recover import diagnose
    rows = [START]*31
    for s in (1, 2, 4, 8):
        rows[s-1] = (0, 0, 0, 256)
    result = diagnose(START, rows)
    assert result["pair_model"] is None and result["minimum_changed_schedules"] == 1

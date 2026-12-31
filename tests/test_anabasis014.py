from itertools import combinations, permutations
import json
from pathlib import Path

import pytest

from research.anabasis014 import keep, score


def test_frozen_replay():
    result = score.run()
    assert json.loads(json.dumps(result)) == json.loads(
        Path(score.__file__).with_name("report.json").read_text())
    assert all(not group["failures"] for group in result.values())
    panel = result["panel"]
    assert panel["counts"]["admitted"] == 537
    assert panel["classes"] == [115, 51, 186]
    assert panel["counts"]["joint_rows"] == panel["counts"]["kept_rows"] == 1528
    assert panel["counts"]["unrestricted_loss"] == panel["counts"]["compressed"] == 278
    assert panel["strict_premiums"] == 28
    assert result["ancestry"]["counts"]["reopened"] == 69
    assert result["four"]["counts"]["cases"] == 24720


def test_premium_witness_requires_every_literal_row():
    rows = ((3, 0), (5, 1), (6, 1), (7, 1))
    full = score.support(3, rows)
    assert score.oracle(rows, full) == [3, 3, 4]
    for perm in permutations(rows):
        assert keep.keep(perm) == rows
    for part in combinations(rows, 3):
        assert score.support(3, part) != full
    assert keep.boundary(rows) == rows[:3]
    assert score.old_review(rows[:3], True) == {3, 4}
    assert score.old_review(rows, True) == {4}


def test_both_promises_matter_on_a_real_deletion():
    rows = tuple((x, int(bool(x & 4))) for x in range(1, 8))
    kept = keep.keep(rows)
    assert len(kept) < len(rows)
    assert score.support(3, rows) == score.support(3, kept)
    for x, _ in set(rows)-set(kept):
        rival = sum(y << m for m, y in rows) ^ (1 << x)
        assert rival in score.unrestricted(kept) - score.unrestricted(rows)


def test_admissible_requires_separate_explanations():
    rows = ((5, 0), (6, 0), (7, 1))
    assert keep.keep(rows)
    assert all(score.support(3, rows))
    assert not score.old_review(rows, True) & {0, 1, 2, 4}
    other = ((3, 1), (5, 1), (7, 0))
    with pytest.raises(ValueError, match="monotone"):
        keep.keep(other)
    with pytest.raises(ValueError, match="parity"):
        keep.keep(((1, 0), (2, 0), (3, 1)))


def test_no_extra_selection_channel():
    for rows in keep.panel():
        if all(score.support(3, rows)):
            core = keep.keep(rows)
            assert keep.keep(reversed(rows)) == core
            assert keep.keep(core) == core
            assert set(core) <= set(rows)


def test_past_pulses_are_indispensable():
    for rows, _ in score.past():
        assert keep.keep(rows) == rows
        for part in combinations(rows, 2):
            assert len(score.old_review(part, True)) == 2


def test_bad_input():
    assert keep.keep(()) == ()
    for rows in (((1, 0), (1, 0)), ((0, 1),), ((1, 2),)):
        with pytest.raises(ValueError):
            keep.keep(rows)

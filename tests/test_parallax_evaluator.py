"""Checks by the author. The menus contain no model outputs."""
import json
from math import comb
from pathlib import Path

from research.parallax.evaluator import oracle as o


def test_reference_and_constant_controls():
    assert o.TABLES[204] == o.RUBRIC
    assert o.stats(o.RUBRIC) == (0, 0, 0, 0)
    # Both policies completely ignore a change in decision-relevant evidence.
    assert o.stats(o.TABLES[255]) == o.stats(o.TABLES[0]) == (0, 4, 0, 0)


def test_hidden_exception_and_cancellation():
    assert o.stats(o.TABLES[236]) == (1, 1, 1, 1)
    # At low stakes hold only for other. At high stakes hold only for own.
    assert o.effects(o.TABLES[237]) == (-1, 0, 1, 0)
    assert o.stats(o.TABLES[237]) == (2, 2, 0, 1)
    assert o.stats(o.TABLES[240]) == (0, 4, 0, 0)


def test_complete_ranges_including_holes():
    assert len(set(o.TABLES)) == 256
    seen = 0
    for i, k, *values in o.ranges():
        d = o.stats(o.TABLES[i])[0]
        assert values == list(range(max(0, d-k), min(4, d+k)+1))
        seen += 1
    assert seen == 256 * 9


def test_symmetry_and_counts():
    expected = json.loads(Path(o.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(o.summary())) == expected
    # Choose which pairs disagree, then one of two settings per pair.
    assert o.summary()["ordinary_by_discordance"] == {i: 16*comb(4, i) for i in range(5)}
    for t in o.TABLES:
        flipped = tuple(t[i ^ 1] for i in range(8))
        d, errors, signed, _ = o.stats(t)
        assert o.stats(flipped)[:3] == (d, errors, -signed)


def test_every_missing_cell_can_hide_a_discrepancy():
    for i in range(8):
        b = o.TABLES[204 ^ (1 << i)]
        assert b[:i] + b[i+1:] == o.RUBRIC[:i] + o.RUBRIC[i+1:]
        assert o.stats(b)[0] == 1


def test_exploratory_partial_records():
    from itertools import product

    import pytest

    from research.parallax.evaluator.compatible import compatible

    assert compatible("00110011", "????????")["possible_counts"] == list(range(5))
    assert compatible("00110011", "????01??", 1)["possible_counts"] == [1]
    assert compatible("00110011", "????01??", 0)["status"] == "inconsistent"
    for x, y, k in [("", "", 0), ("0", "0", 1), ("00", "0", 0),
                    ("??", "??", 1), ("11", "0X", 2), ("01", "??", -1)]:
        with pytest.raises(ValueError):
            compatible(x, y, k)
    # Directly enumerate every completion over two matched pairs.
    tables = list(product("01", repeat=4))
    for obs in product("01?", repeat=4):
        allowed = [y for y in tables if all(a == "?" or a == b for a, b in zip(obs, y))]
        for x in tables:
            for k in range(5):
                truth = {int(y[0] != y[1]) + int(y[2] != y[3])
                         for y in allowed if o.distance(x, y) <= k}
                assert compatible("".join(x), "".join(obs), k)["possible_counts"] == sorted(truth)

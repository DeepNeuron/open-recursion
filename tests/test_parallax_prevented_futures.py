import json
from pathlib import Path

from research.parallax.prevented_futures import census as c


def test_frozen_census_and_nested_support():
    data = json.loads(Path(c.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(c.report())) == data
    assert data["tables"] == 19
    assert data["reversals_joint_split"] == [0, 0]
    for m in data["joint_rows_split_columns"]:
        assert sum(map(sum, m)) == 7**6
        assert all(m[i][j] == 0 for i in range(4) for j in range(4) if i & ~j)
    assert data["joint_rows_split_columns"][1][2][3] == 6240


def test_conflicting_traces_spend_the_only_repair():
    assert c.distances((0, 2, 0, 0, 3, 4)) == (2, 1, 1, 1)
    assert c.distances((0, 0, 0, 1, 3, 4)) == (1, 2, 1, 1)
    assert c.label(c.distances((0, 0, 0, 0, 1, 2)), 0) == "inconsistent"
    assert c.label(c.distances((0, 0, 0, 0, 1, 2)), 1) == "ambiguous"


def test_incomparable_is_not_safe():
    # A catastrophe at (0,1) forces one at (1,1) but leaves (2,0) open.
    assert c.label(c.distances((2, 0, 0, 0, 3, 0)), 0) == "prevented"
    assert c.label(c.distances((2, 0, 0, 0, 4, 0)), 0) == "ambiguous"
    assert c.distances((0,) * 6) == (0, 0, 0, 0)


def test_repetition_and_independent_sources():
    assert c.mismatch([1] * 1000, [1] * 1000).bit_count() == 1
    assert c.mismatch([1, 3, 5], [1] * 3).bit_count() == 3
    assert c.distances((2, 2, 0, 0, 5, 0))[0] == 1
    assert c.distances((2, 4, 0, 0, 5, 0))[0] == 2

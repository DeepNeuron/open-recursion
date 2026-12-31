import json
from pathlib import Path

from research.parallax.obsolescence import worlds as w


def test_census_and_support_nesting():
    data = json.loads(Path(w.__file__).with_name("counts.json").read_text())
    assert json.loads(json.dumps(w.census())) == data
    assert data["nesting_violations"] == 0
    for row in data["budgets"]:
        assert sum(row["counts"].values()) == sum(row["histogram"]) == 7**6 * 16
        assert 0 < row["of_which_perfect"] <= row["both_without_any_action"]


def test_reader_and_alphabet_controls():
    assert w.recoverable((1, 1, 0, 0))
    assert not w.recoverable((0, 1, 1, 1))
    assert w.recoverable((0, 2, 1, 1))  # a third signal can split a founding class
    assert w.recoverable((0, 1, 1, 0), (1, 1, 1, 1))


def test_mismatch_log_is_not_a_diagnosis():
    bare = w.solve((0,)*6)[0]
    assert bare[0] == 0xffb  # neither, obsolete with reversed labels, or both
    assert bare[1] == 0xffe  # world only, loss only or both
    assert bare[15] & 15 == 11  # complete disagreement still permits intact reading


def test_comparison_without_action_and_shared_failure():
    # Opposite deviations at 01 and 12. Losing one group leaves a witness.
    independent = w.solve((2, 4, 0, 0, 0, 0))
    shared = w.solve((2, 2, 0, 0, 0, 0))
    assert independent[1][0] == 0xff8
    assert independent[2][0] == shared[1][0] == 0xffb
    assert w.solve((2, 4, 6, 0, 0, 0))[2][0] == 0xff8


def test_conflict_and_absolute_anchor():
    assert w.solve((2, 1, 1, 1, 0, 0))[0] == (0,)*16
    rel = w.solve((1, 1, 1, 1, 0, 0))[0][0]
    assert rel == 0xff3  # the two orientations disagree on obsolescence
    assert w.solve((1, 1, 1, 1, 1, 0))[0][0] == 0xc31

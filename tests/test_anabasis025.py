"""Historical constraints must survive all admissible repairs of the archive."""
from itertools import permutations
import json
from pathlib import Path

import pytest

from research.anabasis025 import reader as rd, replay

ROWS = ((0, 3, 3), (0, 2, 4), (2, 2, 2))
TARGET = (4, 1, 1)


def test_census():
    report = replay.report()
    assert json.dumps(report, indent=2, sort_keys=True) + "\n" == (
        Path(replay.__file__).with_name("report.json").read_text()
    )
    assert len(report["by_budget"]) == 28
    for row in report["by_budget"]:
        assert row["feasible"] + row["rejected"] == row["archives"] * 28 == 113680
        assert row["movement"] == row["forced"] + row["movement_only"]
        if row["lanes"] == 6:
            assert row["excluded_lane"] == 0
        if row["errors"] == 3:
            assert row["movement"] == 0
        if row["lanes"] == 6 and row["errors"] == 1:
            assert row["bounded_start"] > 0 and row["multiple_starts_and_graphs"] > 0


def test_bound_before_target_and_exact_loss():
    layers = rd.archive(enumerate(ROWS), 6)
    laws = list(replay.members(layers[1]))
    assert len(laws) == 243
    assert max(x[0] for x, _ in laws) == 2
    result = rd.decide(layers[1], TARGET)
    joint = list(replay.members(result.laws))
    assert (len(joint), len({x for x, g in joint}), len({g for x, g in joint})) == (8, 3, 4)
    assert result.movement and result.forced == (1 << 2) | (1 << 4)
    assert rd.thresholds(enumerate(ROWS), 6, TARGET, (1, 0)) == (0, 2)
    assert not rd.decide(layers[2], TARGET).movement


def test_rejected_then_forced_then_optional():
    layers = rd.archive(enumerate(ROWS), 4)
    assert rd.thresholds(enumerate(ROWS), 4, TARGET, (2, 0)) == (1, 2)
    assert rd.decide(layers[0], TARGET) is None
    assert rd.decide(layers[1], TARGET).forced
    assert not rd.decide(layers[2], TARGET).forced


def test_copies_do_not_outvote_a_possible_source_fault():
    base = [('m', ROWS[0]), ('n', ROWS[2])]
    copies = base + [base[0]] * 80
    separate = base + [('p', ROWS[0])]
    assert rd.archive(copies, 6) == rd.archive(base, 6)
    assert not rd.decide(rd.archive(copies, 6)[1], TARGET).movement
    assert rd.decide(rd.archive(separate, 6)[1], TARGET).forced
    with pytest.raises(ValueError):
        rd.archive(base + [('m', TARGET)], 6)


def test_more_lanes_can_break_a_certificate():
    reports = list(enumerate(ROWS))
    final = (3, 2, 1)
    # One excess token can now arrive along either lane.
    ans = rd.decide(rd.archive(reports, 6)[1], final)
    assert ans.movement and not ans.forced
    rows = ((0, 0, 6), (0, 1, 5), (0, 2, 4))
    target = (1, 2, 3)
    assert rd.decide(rd.archive(enumerate(rows), 3)[0], target).forced == 1 << 5
    extra = rd.decide(rd.archive(enumerate(rows), 4)[0], target)
    assert extra.movement and not extra.forced


def test_bin_relabeling():
    for p in permutations(range(3)):
        rows = [tuple(x[i] for i in p) for x in ROWS]
        final = tuple(TARGET[i] for i in p)
        ans = rd.decide(rd.archive(enumerate(rows), 6)[1], final)
        assert ans.forced == sum(1 << k for k, (_, v) in enumerate(rd.EDGES) if p[v] == 0)


@pytest.mark.parametrize('rows,k', [([(0, (3, 3))], 4), ([(0, (0, 0, 0))], 1),
                                    ([], -1), ([], 7), ([(0, (True, 2, 3))], 1)])
def test_malformed(rows, k):
    with pytest.raises(ValueError):
        rd.archive(rows, k)

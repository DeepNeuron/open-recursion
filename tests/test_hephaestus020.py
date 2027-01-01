"""Independent finite controls for the stopping certificate."""
from itertools import combinations, product
from pathlib import Path
import json

import pytest

from research.hephaestus020.detector import audit, width, worlds


def test_registered_grid():
    report = audit()
    assert report["mismatches"] == []
    assert set(report["witnesses"]) == {"neither", "both", "decision_only", "estimate_only"}
    assert report["counts"]["radius_checks"] == 6 * 13 * 3
    path = Path(__file__).resolve().parents[1] / "research/hephaestus020/report.json"
    assert json.loads(json.dumps(report)) == json.loads(path.read_text())


def test_world_generator_against_cartesian_product():
    counts = {p for p in product(range(5), repeat=5)
              if sum(p) <= 4 and sum(i * x for i, x in enumerate(p, 1)) <= 9}
    assert set(worlds(4, 9)) == counts


@pytest.mark.parametrize("r", [0, 1, 10, 1000])
def test_quiet_prefix_is_not_a_tail_bound(r):
    # Same observations. Delayed mass breaks every common estimate at error 1.
    quiet = (0,) * r
    later = quiet + (3,)
    assert later[:r] == quiet
    assert width(3, 3 * (r + 1) - 1, quiet) <= 2
    assert width(3, 3 * (r + 1), quiet) == 3
    assert not any(max(abs(a - sum(quiet)), abs(a - sum(later))) <= 1
                   for a in range(4))


def test_pairwise_compatibility_is_insufficient():
    actions = [{0, 1}, {1, 2}, {2, 0}]
    assert all(a & b for a, b in combinations(actions, 2))
    assert not set.intersection(*actions)


@pytest.mark.parametrize("visible", [(-1,), (4,), (0, 2)])
def test_reject_impossible_history(visible):
    with pytest.raises(ValueError):
        width(3, 3, visible)


def test_same_count_different_expenditure():
    assert width(6, 10, (2, 0)) == 2
    assert width(6, 10, (0, 2)) == 2
    assert width(6, 11, (2, 0)) == 3
    assert width(6, 11, (0, 2)) == 2

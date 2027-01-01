"""Check certificates against complete sequences and against small explicit controls."""

from itertools import permutations
import json
from pathlib import Path

import pytest

from research.anabasis024 import reader, replay

FINAL = (0, 1, 3, 4)
LANES = ((0, 1), (1, 2), (2, 3), (3, 2))


def mask(*edges):
    return sum(1 << reader.EDGES.index(e) for e in edges)


def run(stock, *edges):
    assert len(set(edges)) == len(edges)
    x = list(stock)
    for u, v in edges:
        assert x[u] > 0
        x[u] -= 1
        x[v] += 1
    return tuple(x)


def test_census():
    result = replay.report()
    assert json.dumps(result, indent=2, sort_keys=True) + "\n" == (
        Path(replay.__file__).with_name("report.json").read_text()
    )
    for r in result["by_cap"].values():
        assert r["feasible"] + r["rejected"] == 4096 * 165
        assert r["movement_required"] == r["forced_cells"] + r["movement_without_common_lane"]
    partial = result["by_cap"]["3"]
    assert partial["forced_multiple_starts_multiple_orders"] > 0
    assert partial["group_only_instances"] > 0
    assert result["by_cap"]["8"]["movement_required"] == 0


def test_group_certificate_under_every_relabeling():
    for p in permutations(range(4)):
        ab, bc, cd, dc = [(p[u], p[v]) for u, v in LANES]
        final = tuple(FINAL[p.index(i)] for i in range(4))
        assert reader.read(mask(ab, bc, cd, dc), final, 3) == (True, mask(bc, cd), mask(bc))
        assert reader.read(mask(ab, cd, dc), final, 3) is None


def test_ambiguous_start_and_even_relative_order():
    ab, bc, cd, _ = LANES
    assert run((0, 2, 3, 3), bc, cd) == FINAL
    assert run((0, 2, 3, 3), cd, bc) == FINAL
    assert run((1, 1, 3, 3), ab, bc, cd) == FINAL


def test_hidden_lane_defeats_attribution():
    assert run((1, 1, 3, 3), (0, 3)) == FINAL
    assert reader.read(mask(*LANES, (0, 3)), FINAL, 3) == (True, 0, 0)


def test_relax_preparation_and_hide_a_cycle():
    assert run(FINAL, (2, 3), (3, 2)) == run(FINAL) == FINAL
    for cap in (4, 8):
        assert reader.read(mask(*LANES), FINAL, cap) == (False, 0, 0)


@pytest.mark.parametrize("args", [(-1, FINAL, 3), (4096, FINAL, 3), (1, FINAL, 1),
                                  (1, (0, 1, 7), 2), (1, (-1, 2, 3, 4), 3)])
def test_invalid_evidence(args):
    with pytest.raises(ValueError):
        reader.read(*args)

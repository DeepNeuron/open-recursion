"""A forced line, a forced branch, and the price of bypassing a middle."""

from itertools import permutations
import json
from pathlib import Path

import pytest

from research.anabasis023 import reader, replay


def test_census():
    report = replay.replay()
    assert json.dumps(report, indent=2, sort_keys=True) + "\n" == (
        Path(replay.__file__).with_name("report.json").read_text()
    )
    totals = report["totals"]
    assert totals["indirect_pairs"] == totals["common_middle"] + totals["no_common_middle"]
    assert totals["at_minimum"] > totals["plus_one"] > totals["unlimited"] == 0


def test_chain_under_all_positive_costs_and_forced_star():
    line = reader.infer({0, 1, 3, 7, 15})
    assert line.universal_line and line.optima == {frozenset(zip(range(4), range(1, 5)))}
    star = reader.infer({0, 1, 2, 4, 8})
    assert star.optima == {frozenset((0, i) for i in range(1, 5))}
    assert not star.universal_line


def test_some_middle_but_no_common_middle():
    ans = reader.infer({0, 1, 2, 3, 4})
    assert (1, 2) in ans.indirect
    assert all(ans.excess[1, j, 2] == 0 for j in (0, 3, 4))
    assert any({(0, 1), (0, 2)} <= g for g in ans.optima)
    assert any({(1, 3), (2, 3)} <= g for g in ans.optima)


def test_one_extra_difference_is_not_always_enough():
    ans = reader.infer({0, 1, 2, 7, 31})
    assert ans.cost == 6 and len(ans.optima) == 2
    assert ans.excess[0, 3, 4] == 2  # vertex 3 denotes 00111
    assert ans.excess[1, 0, 2] == 1


def test_reweighting_can_break_a_unique_line():
    words = [0, 1, 2, 5, 6]
    ans = reader.infer(words)
    assert len(ans.optima) == 1 and not ans.universal_line
    original = next(iter(ans.optima))
    assert reader.line(original)
    # The third bit changes twice along the original. Joining 5 to 6
    # instead of 1 to 5 drops one expensive change.
    other = (original - {(1, 3)}) | {(3, 4)}
    assert other in reader.TREES

    def cost(graph):
        return sum(d.bit_count() + 2 * bool(d & 4) for d in
                   (words[i] ^ words[j] for i, j in graph))

    assert cost(other) < cost(original)


def test_relabeling_preserves_all_bypass_costs():
    words = (0, 1, 2, 7, 31)
    expected = reader.infer(words)
    for perm in permutations(range(5)):
        changed = [13 ^ sum((x >> j & 1) << p for j, p in enumerate(perm)) for x in words]
        answer = reader.infer(reversed(changed))
        old = [changed.index(v) for v in sorted(changed)]
        for (i, j, k), gap in answer.excess.items():
            x, z = sorted((old[i], old[k]))
            assert expected.excess[x, old[j], z] == gap


@pytest.mark.parametrize("bad", [range(4), range(6), {0, 1, 2, 3, 32}])
def test_bad_profiles(bad):
    with pytest.raises(ValueError):
        reader.infer(bad)

"""Independent cuts, threshold completions and explicit policy witnesses."""

from itertools import combinations, combinations_with_replacement, permutations

import pytest

from research.hephaestus017 import transfer as t


def route_cuts(by_feature, remove_bearer=False):
    # All paths are permutations of the three changes.
    paths = []
    for order in permutations((1, 2, 4)):
        x, path = 0, set()
        for feature in order:
            path.add(feature if by_feature else (x, x + feature))
            x += feature
        paths.append(path)
    if remove_bearer:
        paths = [p for p in paths if not any(
            a == 1 if by_feature else a[1] - a[0] == 1 for a in p)]
    keys = set().union(*paths)
    for size in range(len(keys) + 1):
        if any(all(path.intersection(cut) for path in paths)
               for cut in combinations(keys, size)):
            return size


def test_cut_values_and_disconnection():
    assert len(t.EDGES) == 12
    for disconnected in (False, True):
        edges = tuple(e for e in t.EDGES if not disconnected or e[2] != 1)
        assert t.cuts(edges) == tuple(route_cuts(b, disconnected) for b in (False, True))
    assert t.cuts() == (3, 1)
    assert t.report()["cuts_without_bearer"] == (0, 0)


def test_calibration_and_all_completions():
    fits = [r for r in combinations_with_replacement(range(9), 8)
            if all(r[h-1] >= g for g, h in t.YES) and all(r[h-1] < g for g, h in t.NO)]
    assert len(fits) == 81
    for d in range(9):
        mandatory = {(g, h) for g, h in t.GRID if h > d
                     and all(r[h-d-1] >= g for r in fits)}
        assert mandatory == t.shifted(d)
        for gain, loss in t.GRID:
            size = sum(max(0, r - gain + 1) for r in
                       [min(row[j] for row in fits) for j in range(max(0, loss - d))])
            assert len(t.forced(d, (gain, loss))) == size


def monotone(cells):
    return all((g == 1 or (g-1, h) in cells) and (h == 8 or (g, h+1) in cells)
               for g, h in cells)


@pytest.mark.parametrize("d", range(9))
def test_every_target_and_complete_exclusion(d):
    for target in [None, *t.GRID]:
        for shared in (False, True):
            policy = t.witness(d, target, shared)
            assert all(monotone(row) for row in policy)
            assert t.YES <= policy[0] and not t.NO & policy[0]
            assert not policy[7] if target is None else target not in policy[7]
            costs = t.violations(policy, d)
            assert costs[int(shared)] == (1 if shared else 3) * len(t.forced(d, target))


def test_priority_vs_denial():
    table = t.report()["cases"]
    assert [x["target"]["shared"] for x in table] == [8, 4, 2, 0, 0, 0, 0, 0, 0]
    assert [x["exclude_all"]["shared"] for x in table] == [24, 18, 12, 8, 4, 2, 0, 0, 0]
    assert t.TARGET not in t.shifted(3)
    assert (2, 6) in t.shifted(3)
    assert (3, 8) in t.shifted(3)
    # At 6 the minimum is zero but a more protective policy remains admissible.
    assert t.violations((t.SELF,) * 8, 6) == (0, 0)
    assert t.violations(t.witness(6, None, True), 6) == (0, 0)


def test_matched_access_does_not_force_a_rule():
    protect = (t.SELF,) * 8
    exclude = tuple(frozenset() if v & 1 else t.SELF for v in t.NODES)
    assert protect[0] == exclude[0] and protect[7] and not exclude[7]
    assert t.violations(protect, 0) == (0, 0)
    assert t.violations(exclude, 0) == (96, 24)
    # The three incoming edges can be cheaper than changing the whole bearer face.
    assert t.violations(t.witness(0, None, False), 0) == (72, 72)


@pytest.mark.parametrize("d", [-1, 9, True, 0.5])
def test_invalid_allowance(d):
    with pytest.raises(ValueError):
        t.shifted(d)

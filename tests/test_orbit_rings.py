"""Native replay has a separate pinned extractor. These tests run offline."""
import json

import pytest

from research.parallax.orbit129.rings.replay import HERE, check
from research.parallax.orbit129.rings.schedule import (
    census, direct_schedule, labelled_rings, lifted_cycle, matchings, quotient_order, subsets,
)


def frozen():
    return json.loads((HERE / 'observations.json').read_bytes())


def test_native_panel():
    assert check(frozen()) == (48, 5)


@pytest.mark.parametrize('change', ['drop', 'reverse', 'shortcut', 'checker'])
def test_corrupt_evidence(change):
    data = frozen()
    cases = data['cases']
    if change == 'drop':
        del cases['broken']
    elif change == 'reverse':
        cases['triangle']['sources'] = [1, 2, 0]
    elif change == 'shortcut':
        cases['square']['sources'][0] = 1
    else:
        cases['shortcut']['failed340'] = [[0, 1, 2]]
    with pytest.raises(ValueError):
        check(data)


def test_census():
    assert len(set(matchings(range(6)))) == 15
    assert len(labelled_rings()) == 16
    assert census() == {None: 18894, 1: 39268, 2: 3262, 3: 16}


@pytest.mark.parametrize('n', [2, 3, 4, 5, 8])
def test_every_proper_subfamily(n):
    pairs = [(i, n+i) for i in range(n)]
    edges = pairs + [(i, n+(i+1) % n) for i in range(n)]
    for selected in subsets(pairs):
        assert (quotient_order(2*n, edges, selected) is None) == (len(selected) == n)
        assert lifted_cycle(2*n, edges, selected) == (len(selected) == n)


def test_unselected_pair_is_split_not_deleted():
    # Leaving region 2 open permits 2u, 0u, 0v, 1u, 1v, 2v in that order.
    edges = [(0, 3), (1, 4), (2, 5), (2, 3), (0, 4), (1, 5)]
    order = direct_schedule(6, edges, edges[:2])
    assert order == (2, 0, 3, 1, 4, 5)
    assert direct_schedule(6, edges, edges[:3]) is None


def test_exterior_path_cannot_be_ignored():
    edges = [(0, 1), (1, 2), (0, 2)]
    assert quotient_order(3, edges, [(0, 2)]) is None
    assert lifted_cycle(3, edges, [(0, 2)])
    assert direct_schedule(3, edges, [(0, 2)]) is None


def test_minimum_failure_keeps_exterior_paths():
    from research.parallax.orbit129.rings.diagnose import minimum_failure

    # 0 → 6 → 4 becomes a dependency through an uncontracted event.
    edges = [(0, 3), (1, 4), (2, 5), (0, 6), (6, 4), (1, 5), (2, 3)]
    pairs = [(0, 3), (1, 4), (2, 5)]
    assert minimum_failure(edges, pairs) == (0, 1, 2)
    assert minimum_failure(edges + [(1, 3)], pairs) == (0, 1)
    assert minimum_failure(edges + [(6, 3)], pairs) == (0,)
    assert minimum_failure(edges[:-1], pairs) == ()
    with pytest.raises(ValueError, match='overlapping'):
        minimum_failure(edges, [(0, 3), (1, 3)])
    with pytest.raises(ValueError, match='acyclic'):
        minimum_failure(edges + [(3, 0)], pairs)

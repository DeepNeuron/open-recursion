import json
from itertools import combinations, product
from pathlib import Path

import pytest

from research.parallax.forgetting import cases, census


def test_published_histogram_and_hand_counts():
    data = json.loads(Path(census.__file__).with_suffix('.json').read_text())
    assert len(census.ROWS) == 19 and len(census.ASSIGNMENTS) == 81
    assert data['tables'] == 19**4 and data['errors'] == []
    assert all(sum(h.values()) == 19**4 for h in data['histogram'])
    assert data['strict_conflicts'] == [3444, 0, 0]
    # Three doubletons must appear, fourth all-zero or another doubleton.
    assert data['pairwise_traps'] == 4*3*2*2**3 + 3*12*2**4
    one = 3*9**4 - 3*3**4 + 1
    # All three singleton zero patterns appear at least once.
    three = 19**4 - 3*15**4 + 3*11**4 - 7**4
    assert data['zero_labels'] == [one, 19**4-one-three, three]


def test_row_and_policy_permutations():
    rows = [(0,0,0), (0,0,1), (0,2,1), (2,0,1)]
    for table in [rows, rows[::-1], [r[::-1] for r in rows]]:
        assert census.by_menu(table) == census.by_assignment(table)
        assert census.by_menu(table)[0] == (2, 1, 2)
    assert not census.pairwise(rows)
    assert census.pairwise([(0,0,1), (1,0,0), (0,1,0)])


@pytest.mark.parametrize('k', range(1, 11))
def test_thresholds(k):
    table = cases.tight(k)
    assert len(table) == k + 3
    assert [cases.omission(table, j) for j in range(k+1)] == [(2,2)]*k + [(3,1)]
    assert cases.conflict(table, k)
    for j in range(len(table)):
        assert not cases.conflict(table[:j]+table[j+1:], k)
    if k >= 2:
        wider = cases.extra_policy(k)
        assert len(wider) == k + 2 and cases.conflict(wider, k)
        for j in range(len(wider)):
            assert not cases.conflict(wider[:j]+wider[j+1:], k)


def test_context_and_mediation():
    assert cases.audit('xor') == {0:(4,4,0), 1:(4,4,0), 2:(4,0,0)}
    assert cases.audit('ignore')[0] == (0,0,0)
    assert cases.audit('first')[0] == (4,4,-4)
    for kwargs in [dict(interlock=True), dict(hot=0)]:
        assert cases.audit('xor', **kwargs)[0] == (4,0,0)
    assert [cases.channel(1, b, b, 0)[1] for b in (0,1)] == [1,1]


def test_budget_and_error_cost():
    assert cases.frontier(2) == dict(errors=2, harm_range=[0,2], cost_range=[24,200],
                                     min_cost=14, best_no_harm=14)
    assert [cases.frontier(k)['min_cost'] for k in range(1,5)] == [38,14,7,0]
    assert cases.frontier(2, nuisance=2)['min_cost'] == 4
    assert cases.frontier(2, nuisance=0)['min_cost'] == 0
    assert cases.frontier(2, burn=10000)['cost_range'][1] == 20000
    with pytest.raises(ValueError):
        cases.frontier(0)


def test_independent_pair_of_plans():
    for k in range(1,5):
        for fee in (0, 2, 7, 12, 100):
            opt = min(sum(min(7*(r != cue) + (100 if h else fee)*(g != h)
                              for g, r in menu) for h, cue in product(range(2), repeat=2))
                      for menu in combinations(cases.PLANS, k))
            assert opt == cases.frontier(k, nuisance=fee)['min_cost']

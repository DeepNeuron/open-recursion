import json
from itertools import product
from pathlib import Path

from research.parallax.value_traces import orders as o, controls as c

ROOT = Path(o.__file__).parent


def test_raw_and_matched():
    result = c.report()
    assert result == json.loads((ROOT/'controls.json').read_text())
    assert len(list(c.histories())) == 2 * 3 * 3 * 3 * 2 * 2
    for k in ('trace_only', 'no_trace', 'confirmed', 'voluntary'):
        assert result[k]['target'] == ['X', 'Y']
    assert result['matched']['target'] == ['X']
    assert result['prevention']['target'] == ['Y']
    for r in result['remove_one'].values():
        assert r['target'] == ['X', 'Y']


def test_cycle_actor_and_ancestry():
    result = c.report()
    assert result['overlap'] == ['gh', 'gk', 'hk']
    assert result['overlap_budget'] == 'XX?'
    assert result['cyclic'] == '!??'
    assert result['pooled'] == 'X??'
    assert result['repeated'] == 1
    assert o.verdicts(o.distances((1,1,1,1,1,1))) == 'X??'
    assert o.verdicts(o.distances((0,0,0,0,0,0))) == '???'


def test_frozen_counts():
    data = o.census()
    assert data == json.loads((ROOT/'counts.json').read_text())
    for row in data['budgets']:
        assert sum(row.values()) == 7**6
        assert row['X'] == row['Y']
    assert not any('XY' in t or 'YX' in t for t in data['transitions'])


def test_one_surviving_group():
    # At budget two the direct comparison and two length-two routes
    # must be monochromatic, pointing alike, with three distinct groups.
    for arc in product(range(7), repeat=6):
        a,b,d,_,e,f = arc
        expected = '?'
        if a == e and b == f:
            if {a,b,d} == {1,2,3}:
                expected = 'X'
            if {a,b,d} == {4,5,6}:
                expected = 'Y'
        assert o.verdicts(o.distances(arc))[-1] == expected


def test_repairs_can_resolve_an_inconsistency():
    # X>A>B>X all one source. Other sources retain the X>Y decision.
    assert o.verdicts(o.distances((1,4,2,1,0,0))) == '!X?'

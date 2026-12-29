"""Same-model tests of PARALLAX VII."""
import json
from pathlib import Path
import pytest

from research.parallax.agenda import audit, oracle
from research.parallax.evaluator_governance.assess import analyze

ROOT = Path(audit.__file__).parent


def example():
    return json.loads((ROOT / 'corner.json').read_text())


def test_registered_grids():
    s = oracle.summary()
    assert s == json.loads((ROOT / 'counts.json').read_text())
    assert s['menu_displays'] == 562500 and s['budget_cases'] == 8192
    assert not s['matching_mismatches'] and s['mixed_only_graphs'] > 0
    assert not s['false_passes']['permitted']['rival_only']


def test_joint_blind_spot_and_full_vi():
    packet = example()
    result = audit.compare(packet)['standards']
    full = analyze(packet['reference'])['all_worlds']
    for mode, details in result.items():
        assert details['reference'] == ('pause' in full[mode]['choices'])
        assert all(details[k] for k in ('display', 'restore_actions', 'restore_worlds'))
    assert not result['undominated']['reference']
    assert result['undominated']['minimum_omission_pairs'] == [[0, 1], [1, 0]]
    assert result['permitted']['reference']
    # Identical display, different full answer.
    packet['reference']['worlds']['custody_available']['loss']['sealed_review'] = [0, 1]
    assert audit.compare(packet)['standards']['undominated']['reference']


def test_blocked_rows_are_mandatory_and_protected_items_stay():
    data = example()
    data['reference']['worlds']['custody_available']['loss']['pause'] = None
    assert audit.compare(data)['standards']['permitted']['minimum_omission_pairs'] == [[1, 0]]
    data['fixed_worlds'].append('custody_available')
    with pytest.raises(ValueError):
        audit.compare(data)
    data['shown_worlds'].append('custody_available')
    assert audit.compare(data)['standards']['permitted']['minimum_omission_pairs'] == []
    assert audit.frontier(['only'], set(), {('only', 'b')}, (), ['b']) == []


def test_tradeoff_frontiers_and_unilateral_failure():
    # Four independent blockers. Two worlds and two rivals can be omitted.
    matching = {(i, i) for i in range(4)}
    assert audit.frontier(range(5), set(), matching, {4}) == [[i, 4-i] for i in range(5)]
    # A square has the same matching size as a diagonal but no (1,1) cover.
    assert audit.frontier(range(3), set(), {(0, 0), (1, 1)}, {2}) == [[0,2],[1,1],[2,0]]
    assert audit.frontier(range(3), set(), {(0,0),(0,1),(1,0),(1,1)}, {2}) == [[0,2],[2,0]]


def test_all_anchored_frontiers_against_deletion_search():
    for g in range(512):
        edges = oracle.edges(g)
        pairs = audit.frontier(range(4), set(), edges, {3})
        for p in range(4):
            for q in range(4):
                brute = any(oracle.removable(edges, r, c) for r in oracle.SUB for c in oracle.SUB
                            if r.bit_count() <= p and c.bit_count() <= q)
                assert any(x <= p and y <= q for x, y in pairs) == brute


def test_invalid_displays_and_empty_panels():
    for key, bad in [('shown_worlds', []), ('shown_actions', ['public_summary']),
                     ('shown_actions', ['pause', 'pause']), ('fixed_actions', ['missing'])]:
        with pytest.raises(ValueError):
            audit.compare(dict(example(), **{key: bad}))
    with pytest.raises(ValueError):
        audit.frontier([], set(), set())

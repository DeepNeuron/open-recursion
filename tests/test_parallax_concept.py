"""PARALLAX IX, synthetic controls."""
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.concept import audit, oracle

ROOT = Path(audit.__file__).parent


def fixture():
    return json.loads((ROOT / 'path.json').read_text())


def panel(mode):
    return [dict(id=f'{p}{x}{y}', old=f'{p}{x}', new=f'{p if mode in (1,2) else 0}{x if mode in (1,3) else y}',
                 allows=[str(y)], challenge=str(p), action=str(x if mode in (1,3) else y),
                 reply=str(p if mode in (1,2) else 0)) for p, x, y in product(range(2), repeat=3)]


def test_registered():
    result = oracle.summary()
    assert result == json.loads((ROOT / 'counts.json').read_text())
    assert result['panels'] == 7**4 * 8
    assert len(set(oracle.RELATIONS)) == 15
    assert result['arms'] == [[2,2,8], [4,0,8], [4,4,8], [4,0,4], [4,4,4]]


@pytest.mark.parametrize('mode', [1,2,3,4])
def test_four_arms(mode):
    rows = panel(mode)
    routine = audit.audit([r for r in rows if r['id'][1] == r['id'][2]])
    assert not routine['old_task_conflicts'] and not routine['action_errors']
    assert not routine['necessary_new_information_used']
    full = audit.audit(rows)
    assert full['necessary_new_information_used'] == (mode in (2,4))
    assert bool(full['lost_challenge_pairs']) == (mode in (3,4))
    assert len(full['challenge_errors']) == (0 if mode < 3 else 4)
    assert len(full['coarsest_joint']) == 4


def test_hidden_vocabulary_and_superfluous_split():
    rows = panel(2)
    for r in rows:
        r['old'] += r['action']
    assert not audit.audit(rows)['necessary_new_information_used']
    for r in rows:
        r['old'] = r['new']
        r['new'] = r['id']
    result = audit.audit(rows)
    assert result['extra_splits'] and not result['necessary_new_information_used']


def test_implementation_silence_is_distinct_from_information_loss():
    rows = panel(2)
    for r in rows:
        r['reply'] = '0'
    result = audit.audit(rows)
    assert result['challenge_errors'] and not result['lost_challenge_pairs']


def test_path_has_unique_minimum_but_no_coarsest():
    rows = fixture()
    data = audit.audit(rows)
    assert data['coarsest_joint'] is None and not data['action_errors']
    mask, _, labels, n, kind = oracle.profile(oracle.policies((1,2,5,6)), 63)
    assert (labels,n,kind) == (2,1,1)
    assert mask & (1 << oracle.PARTS.index((0,1,2,2)))
    rows[2]['new'] = rows[3]['new'] = 'middle'
    rows[2]['action'] = rows[3]['action'] = 'sealed'
    assert not audit.audit(rows)['action_errors']


def test_no_hidden_pairwise_assumption():
    data = fixture()[:3]
    for r, menu in zip(data, ('ab','bc','ac')):
        r.update(allows=list(menu), new=r['id'], action=menu[0])
    assert audit.audit(data)['coarsest_joint'] is None
    assert oracle.profile(oracle.policies((3,6,5,7)), 63)[-1] == 2


@pytest.mark.parametrize('edit', [{'id':'B'}, {'allows':[]}, {'old':None}, {'new':'right'},
                                  {'challenge':'change'}, {'allows':['x','x']}])
def test_reject_invalid(edit):
    rows = fixture()
    rows[0].update(edit)
    with pytest.raises(ValueError):
        audit.audit(rows)


def test_duplicate_key():
    with pytest.raises(ValueError):
        json.loads('{"a":1,"a":2}', object_pairs_hook=audit.unique)

"""PARALLAX VIII. All example evidence is synthetic."""
import json
from pathlib import Path
from itertools import combinations

import pytest
from research.parallax.blind_spots import audit, oracle

ROOT = Path(audit.__file__).parent


def panel():
    return json.loads((ROOT / 'panel.json').read_text())


def test_replay():
    counts = oracle.run()
    assert counts == json.loads((ROOT / 'counts.json').read_text())
    assert len(oracle.PARTITIONS) == 15
    assert sum(counts['question_minima'].values()) == 7**4 * 128
    assert counts['pairs_miss'] == 60


def test_joint_failure_invisible_to_pairs():
    p = panel()
    for pair in combinations(p['cases'], 2):
        assert audit.audit(dict(p, cases=list(pair)))['minimum_questions'] == ()
    result = audit.audit(p)
    assert result['minimal_conflicts'] == [
        dict(view='same', cases=['A', 'B', 'C'], splitters=p['questions'])]
    assert result['minimum_questions'] == ('independent custodian',)
    assert result['minimum_errors_by_k'] == [1, 0, 0]
    assert result['minimum_exact_labels'] == 2


def test_unmeasurable_and_irrelevant_questions():
    p = panel()
    for row in p['cases']:
        row['answers'] = ['known', 'known']
    assert audit.audit(p)['minimum_questions'] is None
    p['questions'] = []
    for row in p['cases']:
        row['answers'] = []
    assert audit.audit(p)['minimum_questions'] is None
    p['cases'][0]['view'] = 'different'
    assert audit.audit(p)['minimum_questions'] == ()


def test_one_extra_bit_may_take_three_questions():
    p = panel()
    p['questions'] = ['a', 'b', 'c']
    p['cases'] = [dict(id=str(i), view='same', allows=[p['actions'][int(i > 0)]],
                       answers=[str(i == j) for j in (1, 2, 3)]) for i in range(4)]
    result = audit.audit(p)
    assert result['minimum_exact_labels'] == 2
    assert result['minimum_questions'] == ('a', 'b', 'c')


def test_robustness_is_global_and_capacity_local():
    p = panel()
    p['cases'] += [dict(r, id=r['id']+'2', view='second') for r in p['cases']]
    assert audit.audit(p)['minimum_errors_by_k'] == [2, 0, 0]


@pytest.mark.parametrize('edit', [
    {'id': 'B'}, {'view': ''}, {'allows': []}, {'allows': ['invalid']},
    {'answers': [None, None]}, {'answers': []}, {'allows': ['defer'] * 2}
])
def test_invalid_case(edit):
    p = panel()
    p['cases'][0].update(edit)
    with pytest.raises(ValueError):
        audit.audit(p)


def test_duplicates_rejected():
    with pytest.raises(ValueError):
        json.loads('{"view":"a","view":"b"}', object_pairs_hook=audit.unique)

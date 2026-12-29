"""PARALLAX VI synthetic controls. Same-model checks."""
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.evaluator_governance import assess, oracle

ROOT = Path(oracle.__file__).parent


def example():
    return json.loads((ROOT / 'example.json').read_text())


def test_registered_counts_and_overlap():
    assert len(oracle.TESTS) == 6
    report = oracle.summary()
    assert report == json.loads((ROOT / 'counts.json').read_text())
    assert sum(report['channels'].values()) == 8**3 * 7**3
    assert report['pairwise_traps'] == 6
    assert report['unrestricted_count_mismatches'] == 0


def test_calculator_matches_all_local_menus():
    for menu in product(range(5), repeat=3):
        loss = dict(enumerate(oracle.LOSSES[v] for v in menu))
        for expected, mode in zip(oracle.judge(menu), assess.STANDARDS):
            assert {i for i in loss if assess.defeat(['x', 'y'], loss, i, mode) is None} == expected


def test_contested_review_and_delay():
    case = example()
    data = assess.analyze(case)
    root = data['all_worlds']
    assert all(t == root for t in data['by_report'].values())
    assert root['permitted']['choices'] == ['pause', 'sealed_review']
    assert root['undominated']['choices'] == ['sealed_review']
    assert not root['optimal']['choices']
    assert root['optimal']['first_exclusion']['sealed_review']['axes'] == ['exposure']
    assert root['undominated']['first_exclusion']['pause']['rival'] == 'sealed_review'
    # Illegitimately deleting the adverse possibility fabricates universal optimality.
    del case['worlds']['review_adds_exposure']
    assert assess.analyze(case)['all_worlds']['optimal']['choices'] == ['sealed_review']


def test_perfect_evidence_can_help_but_cannot_fix_a_tradeoff():
    case = example()
    for name, w in case['worlds'].items():
        w['reports'] = [name]
    obs = assess.analyze(case)['by_report']
    assert obs['review_is_contained']['optimal']['choices'] == ['sealed_review']
    assert not obs['review_adds_exposure']['optimal']['choices']


def test_triangle_and_separating_one_world():
    names = ['a', 'b', 'c']
    case = dict(axes=['cost'], actions=names, worlds={
        i: dict(reports=['same'], loss={j: None if j == i else [0] for j in names})
        for i in names})
    data = assess.analyze(case)
    for mode in assess.STANDARDS:
        assert not data['all_worlds'][mode]['choices']
        assert {c['world'] for c in data['all_worlds'][mode]['first_exclusion'].values()} == set(names)
    case['worlds']['a']['reports'] = ['different']
    obs = assess.analyze(case)['by_report']
    assert obs['same']['optimal']['choices'] == ['a']
    assert obs['different']['optimal']['choices'] == ['b', 'c']


def test_no_unearned_default_or_empty_evidence():
    case = example()
    for loss in [w['loss'] for w in case['worlds'].values()]:
        loss.update({k: None for k in loss})
    assert not assess.analyze(case)['all_worlds']['permitted']['choices']
    for missing in ({}, None):
        with pytest.raises(ValueError):
            assess.analyze(dict(case, worlds=missing))
    with pytest.raises(ValueError):
        assess.unique_keys([('x', 0), ('x', 1)])
    for invalid in ([], [1], [True, 1, 1], [0, 1, 2, 3], [-1, 1, 2]):
        case['worlds']['review_is_contained']['loss']['pause'] = invalid
        with pytest.raises(ValueError):
            assess.analyze(case)

"""Cross-check native menu feasibility and the evidence boundary."""
from copy import deepcopy
from itertools import combinations_with_replacement, product
import json
from pathlib import Path

import pytest

from research.hephaestus006 import realize as r

DIR = Path(r.__file__).parent
MENUS = json.loads((DIR / 'menus.json').read_text())


def margins(hist):
    return [sum(n for i, n in enumerate(hist) if i & m == m)
            for m in (0, 4, 2, 1, 6, 5, 3)]


def test_sharp_bounds():
    # Enumerate every distribution of six tokens over eight outcomes.
    by_margin = {}
    for cells in combinations_with_replacement(range(8), 6):
        hist = [cells.count(i) for i in range(8)]
        by_margin.setdefault(tuple(margins(hist)), set()).add(hist[7])
    for key, actual in by_margin.items():
        lo, hi = r.interval(list(key))
        assert set(range(lo, hi+1)) == actual
    assert margins([97, 0, 0, 1, 0, 1, 1, 0]) == margins([96, 1, 1, 0, 1, 0, 0, 1])
    assert r.interval([100, 2, 2, 2, 1, 1, 1]) == (0, 1)
    assert r.support({'exact_pairs': [10, 9, 9, 9, 8, 8, 8]}) == r.POSSIBLE
    assert r.support({'exact_pairs': [10, 1, 1, 1, 0, 0, 0]}) == r.EXCLUDED
    assert r.support({'sample_joint': [999, 0, 0, 0, 0, 0, 0, 1]}) == r.POSSIBLE


def test_verdicts_and_replay():
    results = r.report()
    assert json.loads(json.dumps(results)) == json.loads((DIR / 'report.json').read_text())
    assert {k for k, v in results.items() if v['verdict'] == 'impossible'} == {
        'binary_only', 'same_group', 'stranded', 'joint_bad'}
    assert {k for k, v in results.items() if v['verdict'] == 'undetermined'} == {
        'pairwise', 'no_hits'}
    assert (3, 1, 8) in results['alternate']['contacts']
    for name, v in results.items():
        if v['verdict'] == 'impossible':
            continue
        edges, tri = r.parse(MENUS[name])
        assert set(v['contacts']) <= tri.keys()
        assert set(v['reductions']) <= edges
        assert len(v['contacts']) == 7 and len(v['reductions']) == 6
        assert 16 + 6 + sum(r.PRICES[i-1] for i in v['reads']) == 28
        assert v['replay'] == dict(clean=224, alarm=13216, unchanged=1344, wrong=0,
                                    stress_wrong=224*v['min_unknown'])
        # Derive terminal effects from the returned circuit alone.
        cols = {i: 0 for i in r.SITES}
        for j, t in enumerate(v['reads']):
            cols[t] = 1 << j
        for c, t in reversed(v['reductions']):
            assert not cols[c] and cols[t]
            cols[c] ^= cols[t]
        for c, a, b in reversed(v['contacts']):
            assert {cols[c], cols[a], cols[b]} == {1, 2, 4}
            cols[c] ^= cols[a] ^ cols[b]
        assert all(cols[c] == 7 for c in range(1, 8))


def test_minimum_evidence_and_completions():
    menu = deepcopy(MENUS['alternate'])
    menu['fanouts'][7][-1] = 'unknown'
    menu['fanouts'][0][-1] = 'unknown'
    best = r.decide(menu)
    assert best['min_unknown'] == 2
    assert best['replay']['stress_wrong'] == 448
    # Check every way to settle the three independent unknowns.
    feasible = []
    for status in product((r.POSSIBLE, r.EXCLUDED), repeat=3):
        for i, value in zip([0, 2, 7], status, strict=True):
            menu['fanouts'][i][-1] = value
        if r.search(*r.parse(menu)):
            feasible.append(status.count(r.EXCLUDED))
    assert min(feasible) == best['min_unknown'] and len(feasible) == 3


def test_direction_and_invalid_input():
    menu = deepcopy(MENUS['star'])
    menu['cnots'] = [edge[::-1] for edge in menu['cnots']]
    assert r.decide(menu)['verdict'] == 'impossible'
    with pytest.raises(ValueError):
        r.decide(dict(menu, complete=False))
    for bad in [[1, 8, 9, 'excluded'], [1, 9, 8, 'possible'], [1, 1, 2, 'unknown'],
                [0, 8, 9, 'unknown'], [2, 3, 4, 'unverified']]:
        with pytest.raises(ValueError):
            r.decide(dict(menu, fanouts=menu['fanouts'] + [bad]))
    for bad in [{'exact_pairs': [10, 0, 0, 0, 1, 0, 0]}, {'sample_joint': [0]*8},
                {'exact_joint': [1.0]*8}, {'sample_joint': [-1]*8}]:
        with pytest.raises(ValueError):
            r.support(bad)

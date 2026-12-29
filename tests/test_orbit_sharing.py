import json

import pytest

from research.parallax.orbit129.sharing.replay import (
    HERE, PANEL, digest, exhaustive, overlap, partition, score,
)


def panel():
    return json.loads((HERE / 'observations.json').read_bytes())['cases']


def test_registered_miss_and_sorted_diagnostic():
    assert digest(HERE / 'Panel.lean') == PANEL
    assert score(panel()) == {'report': 2, 'shape': 1, 'sortedReport': 1}


def test_cross_cut_agreement_is_additional_information():
    # Both local pairs see two different producers. No one bijection works.
    left, right = 'abab', 'abba'
    assert partition(left[:2]) == partition(right[:2])
    assert partition(left[2:]) == partition(right[2:])
    assert partition(left) != partition(right)
    assert partition(left[2:], left[:2]) != partition(right[2:], right[:2])


def test_aliases_and_named_anchors():
    assert partition('xxzz') == partition('zzxx')
    assert partition('xxzz', 'x') != partition('zzxx', 'x')
    assert partition('xz', 'xx') != partition('xz', 'xz')
    assert partition('xz', 'xx') == partition('ab', 'aa')


def test_permutations_agree():
    assert exhaustive() == (1456, 265720)


@pytest.mark.parametrize('name,key,value', [
    ('escape', 'cut', 'closed'), ('oak', 'retained', 1),
    ('elm', 'report', 0), ('ash', 'uses', [0, 0, 1, 1]),
])
def test_replay_rejects_changes(name, key, value):
    cases = panel()
    cases[name][key] = value
    with pytest.raises(ValueError):
        score(cases)


def test_partial_matching_counts_and_completeness():
    # The third and fourth symbols permit either class to be fresh.
    from itertools import permutations

    summaries = {}
    for right in permutations('abcd', 2):
        links = overlap('ab', right)
        summaries.setdefault(links, set()).add(partition('ab' + ''.join(right)))
    assert len(summaries) == 7
    assert sum(len(k) == 2 for k in summaries) == 2
    assert all(len(v) == 1 for v in summaries.values())
    assert len(set.union(*summaries.values())) == 7
    assert overlap('aabb', 'baba') == ((0, 1), (1, 0))

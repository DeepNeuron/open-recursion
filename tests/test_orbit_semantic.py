import json
from itertools import combinations, permutations

import pytest

from research.parallax.orbit129.semantic.compare_support import (
    V, PERMS, image, local_maps, parallax_key, rooted, support, tight_solutions,
)
from research.parallax.orbit129.semantic.replay import (
    HERE, PANEL, REVISION, digest, read_bound, score,
)


def evidence():
    return json.loads((HERE / 'observations.json').read_bytes())


def test_frozen_claims_and_protocol(capsys):
    data = evidence()
    assert data['panel'] == digest(HERE / 'Bounds.lean') == PANEL
    assert data['revision'] == REVISION
    assert data['argumentRecovery'] == 'not_performed'
    assert data['statementEquivalence'] == 'definitionally_equal'
    assert data['shapes'] == 1
    assert len(data['status']) == 4
    for row in data['status'].values():
        assert row['assertionGraph'] == 'unresolved'
        assert row['events'] == 41
        assert 'sorryAx' not in row['axioms']
    score(data)
    text = capsys.readouterr().out
    assert text.count('local maps per patch [6]') == 6
    assert text.count('global maps 0 PARALLAX separated') == 4
    assert 'global maps 72 PARALLAX identified' in text
    assert 'global maps 12 PARALLAX identified' in text


def test_forget_order_and_duplicate_occurrences():
    left = evidence()['cases']['alder']
    reordered = [[k[::-1] for k in reversed(p)] for p in reversed(left)]
    assert support(left) == support(reordered + reordered[:1])
    g = support(left)
    assert parallax_key(g) == parallax_key(image(g, dict(zip(V, 'badecf'))))


def test_support_controls_and_nonconstant_solution():
    cases = evidence()['cases']
    a, b = (support(cases[k]) for k in ('alder', 'birch'))
    assert len(a) == len(b) == 9
    assert len(a & b) == 7
    assert tight_solutions(a) == [(0, 2, 2, 0, 0, 2), (1,)*6, (2, 0, 0, 2, 2, 0)]
    assert tight_solutions(b) == [(1,)*6]
    # All fifteen inequalities tight erase the certificate distinction.
    assert tight_solutions({i+j for i, j in combinations(V, 2)}) == [(1,)*6]
    assert len(PERMS) == 720


def test_no_compatible_choice_of_local_witnesses():
    a, b = (evidence()['cases'][k] for k in ('alder', 'birch'))
    # Even an arbitrary bijection of the three packs cannot align them.
    for order in permutations(b):
        patches = []
        for i, j in combinations(range(3), 2):
            maps = local_maps([a[i], a[j]], [order[i], order[j]])
            patches.append({tuple(p[x] for x in V) for p in maps})
        assert list(map(len, patches)) == [6]*3
        assert not set.intersection(*patches)


def test_fail_closed_on_unsupported_inputs():
    with pytest.raises(ValueError, match='distinct'):
        support([['aa']])
    with pytest.raises(ValueError, match='unbounded'):
        tight_solutions({'ab'})
    with pytest.raises(ValueError, match='missing distinguished'):
        rooted({'ab'}, 'a', 'c')
    with pytest.raises(ValueError, match='constant'):
        read_bound(['local', 0])

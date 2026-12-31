"""Independent enumerations for shared and separate hidden responses."""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import json

import pytest
from research.hephaestus010 import probes as p


def test_designs():
    for blind, width, n in [(False, 4, 36), (True, 6, 28)]:
        d = p.design(blind)
        assert d['optimal_sets'] == n and len(d['inputs']) == width
        for k in range(width):
            assert d['identity_obstructions'][k] == comb(8, k)
        for label, maps in zip(('global', 'partial'), p.worlds(blind)):
            for f in maps:
                xs = d['inputs']
                assert p.classify(xs, [f[i] for i in xs], blind=blind) == label


def test_collisions_and_inconsistent_reads():
    assert p.classify(range(5), range(5)) is None
    assert p.classify([0, 1, 4], [0, 1, 4], blind=False) is None
    with pytest.raises(ValueError):
        p.classify([1, 1], [2, 3])
    with pytest.raises(ValueError):
        p.classify([1], [3, 2])
    with pytest.raises(ValueError):
        p.classify([True], [1])


def test_one_query_cannot_separate():
    for side in combinations(p.X, 4):
        for x, y in product(p.X, repeat=2):
            responses = [y if (x in side) == coin else x for coin in (True, False)]
            assert sorted(responses) == sorted([x, y])


def test_counts_and_minimax_witness():
    assert p.synthesize() == (-1, 1, -1, 1, F(2, 3), 1, 1)
    for y in p.X:
        assert p.shared(y) == (14, 56, 0, 0, 0, 42, 0)
        for side in combinations(p.X, 4):
            assert p.shared(y, side) == (14, 32, 48, 0, 0, 18, 0)
        for z in p.X:
            expected = (28, 70, 84, 0, 0, 42, 0) if y == z else (14, 71, 96, 1, 12, 0, 30)
            assert p.separate(y, z) == expected
            assert p.dot(expected, p.synthesize()) == 0


def test_pattern_and_die():
    for x, z in permutations(p.X, 2):
        for a, b in product(p.X, repeat=2):
            # Direct rule without canonicalization.
            changes = (a != x)+(b != z)
            votes = 0 if changes == 1 else 6
            if changes == 2 and (a == z) != (b == x):
                votes = 5
            assert sum(p.vote(x, z, a, b, r) for r in range(1, 7)) == votes
    with pytest.raises(ValueError):
        p.vote(0, 0, 0, 0, 3)
    with pytest.raises(ValueError):
        p.vote(0, 1, 0, 0, 7)


def test_probe_dependent_sharing_breaks_neutrality():
    # Partial maps, y=0. Only pairs within the same half share.
    # This selection biases the mean in the global direction.
    total = 0
    for i, j in p.PAIRS:
        for a, b in product((0, 1), repeat=2):
            if i//4 == j//4:
                b = a
            u = 0 if i//4 == a else i
            v = 0 if j//4 == b else j
            total += p.synthesize()[p.CODES.index(p.pattern(i, j, u, v))]
    assert total > 0


def test_fixed_threshold():
    n, k, a, b = p.fixed_design()
    assert (n, k) == (59, 35)
    assert max(a, b) < F(1, 20)
    for m in range(1, n+1):
        g, h = [[comb(m, j)*x**j*(y-x)**(m-j) for j in range(m+1)]
                for x, y in [(11, 16), (53, 112)]]
        for t in range(1, m+1):
            if 20*sum(g[:t]) <= 16**m and 20*sum(h[t:]) <= 112**m:
                assert m == n
        if m == n:
            assert a == F(sum(g[:k]), 16**m)
            assert b == F(sum(h[k:]), 112**m)
    # When the floor fails, independent maps wrongly look partial.
    assert 10*sum(comb(n, i) for i in range(k)) > 9*2**n


def test_decision_matches_integral():
    # Integrate the likelihood polynomial over p in [0,1/2].
    for n in range(30):
        for k in range(n+1):
            def left(hits):
                return sum(F((-1)**j * comb(n-hits, j)*2**(n-hits-j), hits+j+1)
                           for j in range(n-hits+1))
            verdict = 'partial' if left(k) >= 40 else 'global' if left(n-k) >= 40 else None
            assert p.decision(n, k) == verdict
            assert (k <= p.cut(n)) == (verdict == 'partial')
            assert (n-k <= p.cut(n)) == (verdict == 'global')
    with pytest.raises(ValueError):
        p.decision(4, 5)


@pytest.mark.parametrize('prob', [F(1, 2), F(7, 8), F(25, 56)])
def test_exact_stopping(prob):
    hits = dict.fromkeys(['global', 'partial', None], F(0))
    for path in product((0, 1), repeat=10):
        result = None
        for i in range(1, len(path)+1):
            result = p.decision(i, sum(path[:i]))
            if result:
                break
        hits[result] += prob**sum(path)*(1-prob)**(10-sum(path))
    assert tuple(hits.values()) == p.operating(prob, 10)


def test_report_and_error():
    r = p.report()
    assert Path(p.__file__).with_name('report.json').read_text() == json.dumps(r, indent=2)+'\n'
    for name, row in r['decisions'].items():
        a, b, abstain = p.operating(F(row['positive_vote']), r['pairs'])
        assert a+b+abstain == 1
        if name == 'independent':
            assert a+b < F(1, 20)
        elif name.startswith('global'):
            assert b < F(1, 40)
        else:
            assert a < F(1, 40)

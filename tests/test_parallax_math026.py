"""Independent checks of the degree bypass, including failed shortcuts."""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
import importlib.util
from itertools import product
import json
from math import comb
from pathlib import Path
import re

import pytest


def load(name):
    path = Path(__file__).resolve().parents[1]/'research/parallax'/name/'audit.py'
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


a = load('math026')
old = load('math025')


def test_panel_and_reference():
    result = a.run()
    assert json.loads(json.dumps(result, default=a.display)) == json.loads(
        (a.HERE/'panel.json').read_text())
    assert a.A == old.A
    assert all(old.BASE[x] == Q(a.reference(x), 882**21) for x in old.GRID)
    assert result['majority']['ratio'] < result['first']['ratio'] < 54
    assert result['signed']['ratio'] < 68
    assert result['majority']['at_235_low'] > 0 > result['majority']['at_235_high']
    assert result['signed']['least_signed'] > Q(3, 10000)


def test_deleting_only_physical_level_99_fails():
    p = old.optimum(11, old.CONTACTS[11])
    # All X = +1, every tree cubic. Every degree-11 logical
    # monomial contributes its entire value to physical degree 99 here.
    removed = sum(old.W[x]*p[x]*old.kraw(x, 11) for x in old.GRID)
    assert Q(53764, 100) < p[441]-removed < Q(53765, 100)
    assert 9+Q(100, 441) < 441*a.A  # affine no-count obstruction


@cache
def sign_sum(n, r):
    return sum(comb(n, j)*(n-2*j)**r for j in range(n+1))


def conditioned(n, i, j, k):
    # Condition on the number of low channels, then use two binomial laws.
    return Q(sum(comb(n, r)*sign_sum(r, i)*sign_sum(n-r, j)*(2*r-n)**k
                 for r in range(n+1)), 4**n)


def test_moments_conditioning_on_the_count():
    for n in range(6):
        for i, j, k in product(range(6), range(5), range(5)):
            assert a.avg(n, i, j, k) == conditioned(n, i, j, k)
    for i, j, k in [(4, 8, 1), (6, 6, 2), (12, 10, 4), (16, 10, 0)]:
        assert a.avg(441, i, j, k) == conditioned(441, i, j, k)


@pytest.mark.parametrize('name,src', [('first', 'first'), ('majority', 'coefficients'),
                                      ('signed', 'signed')])
def test_lean_inputs_and_mutations(name, src):
    seed = a.raw(a.HERE/(src+'.txt'))
    p, d = a.repair(seed)
    text = (a.HERE/'Moments.lean').read_text().split(f'def {name} : List Term := [')[1]
    rows = re.findall(r'\((\d+),(\d+),(\d+),(-?\d+)\)', text.split(']')[0])
    terms = {}
    for i, j, k, c in (map(int, row) for row in rows):
        terms[i, j, k] = c if i+j+k == 1 else c*441**(21-i-j-k)
    assert len(rows) == len(p) and terms == p and d == 441**21*10**8
    assert a.slopes(seed) != (a.A, a.A)
    # Preserving the sum of the two slopes alone is insufficient.
    changed = {key: Q(c, d) for key, c in p.items()}
    changed[a.LOW] += Q(1, 10**7)
    changed[a.HIGH] -= Q(1, 10**7)
    x, y = a.slopes(changed)
    assert x+y == 2*a.A and x != y


def test_vertex_and_boundary_controls():
    assert not a.bounded(-1, 0, 2, -1, 1, 1)
    assert not a.bounded(1, 0, -2, -1, 1, 1)
    assert a.bounded(-1, 0, 1, -1, 1, 1)
    assert a.bounded(1, 0, 0, 0, 1, 1)
    assert not a.bounded(0, 2, 0, -1, 1, 1)
    assert a.bounded(1, 1, 1, -1, -1, 1)


def physical_law():
    # Use the selector representation instead of the advertised coefficients.
    law = {}
    for x in range(64):
        leaves = [1-2*((x >> i) & 1) for i in range(4)]
        w, z = x >> 4 & 1, 2+(x >> 5)
        u, v, c, d = (leaves[i] for i in (w, z, w ^ 1, z ^ 1))
        law[x] = ((u*c+v*d+u*d-v*c)//2, u*v*c*d)
    return law


def test_physical_branches_and_hidden_banks():
    law = physical_law()
    for x, (s, g) in law.items():
        w = (1 << (x >> 4 & 1)) | (1 << (2+(x >> 5)))
        for pair in (w, w ^ 15):
            assert law[x ^ pair] == (-s, g)
            assert {law[x ^ y] for y in range(16) if y & pair == y} == set(
                product([-1, 1], repeat=2))
    for branch, level in [(1, 2), (-1, 3)]:
        spec = [sum(s*(-1)**((m & x).bit_count()) for x, (s, g) in law.items()
                    if g == branch) for m in range(64)]
        assert {m.bit_count() for m, c in enumerate(spec) if c} == {level}
        assert sum(c*c for c in spec) == 64**2//2
        assert [sum(c*c for m, c in enumerate(spec) if m & (1 << i))
                for i in range(6)] == [1024]*4+[1024*(level-2)]*2


def test_influence_by_direct_physical_flips():
    # Condition on the low count in the untouched blocks. Compute fair
    # sign-sum moments by adding one sign at a time, through order 26.
    powers = [(1,)+(0,)*26]
    for _ in range(a.N):
        row = tuple(sum(comb(i, j)*powers[-1][j] for j in range(0, i+1, 2))
                    if i % 2 == 0 else 0 for i in range(27))
        powers.append(row)

    @cache
    def moment_num(n, i, j, k):
        return sum(comb(n, r)*powers[r][i]*powers[n-r][j]*(2*r-n)**k
                   for r in range(n+1))

    def energy(n, poly):
        return Q(sum(x*y*moment_num(n, i+u, j+v, k+t)
                     for (i, j, k), x in poly.items()
                     for (u, v, t), y in poly.items() if (i+u) % 2 == (j+v) % 2 == 0),
                 2**n)

    law = physical_law()

    def check(src):
        first = src == 'first'
        p, d = a.repair(a.raw(a.HERE/(src+'.txt')))
        expected = a.stats(p, d, first)
        assert energy(a.N, p)/d**2 == expected['variance']

        def state(x, tree, f, g, rest):
            # Unaffected trees supply two flags and their product sign.
            z, h = law[x]
            flag = (h, f, g)[tree] if first else (1 if h+f+g > 0 else -1)
            return (z*rest, 0, 1) if flag == 1 else (0, z*rest, -1)

        @cache
        def cost(before, after):
            left, right = a.shift(p, *before), a.shift(p, *after)
            delta = {k: left.get(k, 0)-right.get(k, 0) for k in set(left) | set(right)}
            return energy(a.N-1, {k: x for k, x in delta.items() if x})/(4*d*d)

        influences = []
        for tree, site in product(range(3), range(6)):
            counts = Counter((state(x, tree, *other), state(x ^ (1 << site), tree, *other))
                             for x in range(64) for other in product([-1, 1], repeat=3))
            influences.append(sum(w*cost(*sorted(pair)) for pair, w in counts.items())/512)
        assert max(influences) == expected['peak']

    for src in ('first', 'coefficients', 'signed'):
        check(src)

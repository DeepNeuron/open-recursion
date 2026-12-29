"""Independent coordinate systems for the tail-replacement checks."""
from fractions import Fraction as Q
import importlib.util
from itertools import product
import json
from math import comb
from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[1]/'research/parallax'
spec = importlib.util.spec_from_file_location('tail_audit', ROOT/'math025/audit.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def test_panel():
    result = a.run()
    plain = json.loads(json.dumps(result, default=a.display))
    assert plain == json.loads((ROOT/'math025/panel.json').read_text())
    assert all(c['tail_improves'] and c['ratio_improves'] for c in result['candidates'])
    assert all(c['chebyshev']['tail'] > result['original']['tail']
               for c in result['candidates'])
    assert result['candidates'][-1]['chebyshev']['ratio'] > result['original']['ratio']
    assert result['raw_clip']['aligned'] < result['original']['aligned']


def test_independent_monomials_and_layer_sum():
    # Compare Lean's explicit monomials to every value of the rational
    # solution obtained in a Krawtchouk basis. Include negative layers.
    src = (ROOT/'math025/Layers.lean').read_text()
    d = int(re.search(r'def newDen : Nat := (\d+)', src)[1])
    block = src.split('def candidate ')[1].split('def contacts')[0]
    nums = {int(j): int(c)*(-1)**(int(j)//2)
            for c, j in re.findall(r'(\d+) \* x\^(\d+)', block)}
    assert set(nums) == set(range(1, 12, 2))
    p = a.optimum(11, a.CONTACTS[11])
    m = a.metrics(p, 11)
    vals = []
    for i in range(442):
        x = 441-2*i
        y = sum(c*x**j for j, c in nums.items())
        assert Q(y, d) == (p[x] if x > 0 else -p[-x])
        vals.append(y)
    assert sum(comb(441, i)*v for i, v in enumerate(vals)) == 0
    assert Q(sum(comb(441, i)*v*v for i, v in enumerate(vals)), 2**441*d*d) == m['variance']
    assert Q(sum(comb(441, i)*(441-2*i)*v for i, v in enumerate(vals)),
             2**441*d) == m['aligned']


def test_independent_krawtchouk_and_influence():
    p = a.optimum(11, a.CONTACTS[11])
    total = 0
    for j in range(1, 14, 2):
        coeff = Q(0)
        for x in a.GRID:
            n = (441-x)//2
            v = sum((-1)**k*comb(n, k)*comb(441-n, j-k) for k in range(j+1))
            assert a.kraw(x, j) == v
            coeff += v*a.W[x]*p[x]/comb(441, j)
        if j == 13:
            assert coeff == 0
        total += j*comb(441, j)*coeff**2
    assert total == 2*441*a.metrics(p, 11)['max_influence']


def test_reject_bad_contact_and_shrink():
    with pytest.raises(AssertionError):
        a.optimum(11, (439, 303, -389, -193, 65))
    with pytest.raises(AssertionError):
        a.metrics({x: v*Q(999, 1000) for x, v in a.BASE.items()}, 21)


def test_calibrated_floor_and_mandatory_safe_changes():
    clip, b = a.corrected_clip()
    assert b > a.A
    assert a.first(clip) == a.A
    assert all((clip[x]-b*x)*(a.BASE[x]-clip[x]) >= 0 for x in a.GRID)
    out = a.rare()
    x = out['best_safe_layer']
    mass = out['extra_mass']
    assert 0 < mass < a.W[x]
    assert out['lost_aligned'] == mass*x*(1-a.A*x)
    assert out['support_infimum'] < Q(41, 1000)
    assert out['odd_degree_11_support_floor'] > Q(63, 100)


def test_physical_channel_exclusivity():
    # Compute the two pieces directly from physical leaves, then
    # compare to the original expression in winner and loser roles.
    states = []
    for x, y, u, v, s, t in product((-1, 1), repeat=6):
        a1, c1 = (x, y) if s == 1 else (y, x)
        b1, d1 = (u, v) if t == 1 else (v, u)
        z = (a1*c1+b1*d1+a1*d1-b1*c1)//2
        pair = (x*y+u*v)//2
        cross = (s*(x-y)*(u+v)-t*(x+y)*(u-v))//4
        assert pair*cross == 0 and pair+cross == z and abs(z) == 1
        states.append((2+abs(cross), z))
    for k in (2, 3):
        for sign in (-1, 1):
            assert states.count((k, sign)) == 16
    counts = [0]*10
    for (i, _), (j, _), (k, _) in product(states, repeat=3):
        counts[i+j+k] += 1
    assert counts[6:] == [64**3*b//8 for b in (1, 3, 3, 1)]


def test_nonsymmetric_angular_probe():
    # Two unequal channels on two blocks. Compute signed mask pairings
    # and the physical Walsh degree independently by brute force.
    # First use a parity of two bits, then a conditional cubic selector.
    def row(x):
        i, j, p, q, u, v, s, t = x
        y = (p*q+u*v)//2
        z = (s*(p-q)*(u+v)-t*(p+q)*(u-v))//4
        return (i*j, y, z)
    cube = list(product((-1, 1), repeat=8))
    for f in [lambda x: x[0]*x[1], lambda x: row(x)[1]+row(x)[2],
              lambda x: row(x)[1]-row(x)[2], lambda x: x[1]*x[2]*x[6],
              lambda x: (row(x)[0]+row(x)[2])/2]:
        vals = [f(x) for x in cube]
        coeff = [sum(y*(-1)**((j & m).bit_count()) for j, y in enumerate(vals))
                 for m in range(256)]
        d = max(m.bit_count() for m, c in enumerate(coeff) if c)
        bias = [sum(f(x)*row(x)[i] for x in cube)/256 for i in range(3)]
        assert sum(abs(y)*k for y, k in zip(bias, (2, 2, 3))) <= d


def test_all_input_sign_certificate():
    spec2 = importlib.util.spec_from_file_location('tail_signs', ROOT/'math025/signs.py')
    signs = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(signs)
    result = signs.run()
    assert result['first_moment_cap'] < 9 < result['required']
    assert result['replacement']['degree'] == 117
    assert 80 < result['replacement']['ratio'] < 81
    weights = signs.separator()
    # Same quadrature in the independent Krawtchouk basis.
    for j in range(1, 12, 2):
        assert sum(w*a.kraw(x, j) for w, x in zip(weights, signs.NODES)) == (441 if j == 1 else 0)
    p = signs.table()
    for x in a.GRID:
        assert a.BASE[x]*p[x] > 0
        assert abs(p[x]-a.BASE[x]) < Q(135, 1000)

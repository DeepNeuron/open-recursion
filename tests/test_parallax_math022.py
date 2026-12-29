"""Same-author checks with path weights, direct edges and finite differences."""
from fractions import Fraction as F
import importlib.util
from itertools import product
import json
from math import comb, exp, factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math022'
SPEC = importlib.util.spec_from_file_location('phase_audit', ROOT/'audit.py')
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def test_panel():
    assert a.run() == json.loads((ROOT/'panel.json').read_text())


def path_value(x, t, k):
    # Count agreeing ancestors upwards. Only depths 0 through k vote.
    n = 2**(t+1)
    w = 0
    for leaf in range(n-1, 2*n-1):
        v = leaf
        while v:
            u = (v-1)//2
            if (x >> u) & 1 != v-2*u-1:
                break
            if u < 2**(k+1)-1:
                w += (1+(u == 0))*(1-2*((x >> leaf) & 1))
            v = u
    return w


def test_path_and_influence():
    for t, k in ((1, 1), (2, 1), (2, 2)):
        w, _ = a.table(t, k, 1)
        assert w == [path_value(x, t, k) for x in range(len(w))]
        width = 2**(k+1)
        assert sum(v*v for v in w) == len(w)*(3*width-2)
        for j in range(len(w).bit_length()-1):
            assert sum((v-w[i ^ (1 << j)])**2 for i, v in enumerate(w)) <= 12*len(w)


def test_top_coefficient_and_collision():
    # One fixed path per tree. Integrate out all off-path signs first.
    # A control and a leaf outside each chosen path must not be conflated.
    for t, k in ((1, 1), (2, 1), (2, 2)):
        w, _ = a.table(t, k, 1)
        mask = sum(1 << (2**j-1) for j in range(t+2))
        coeff = F(sum(v*(-1)**((x & mask).bit_count()) for x, v in enumerate(w)), len(w))
        assert coeff == F(2, 2**(t+1))
    # Third mixed difference of the cube over distinct block variables.
    for weights in ((1, -2, 3), (2, 2, 2)):
        total = sum(u*v*w*(7+u*weights[0]+v*weights[1]+w*weights[2])**3
                    for u, v, w in product((-1, 1), repeat=3))
        assert total == 8*factorial(3)*weights[0]*weights[1]*weights[2]
    assert a.tiny(1, 1, 1)['waves'][1]['degree'] == 3  # naive product predicts 9


def test_discontinuous_lookup_direct():
    w, ends = a.table(1, 1, 1)
    ratios = []
    for signs in product((-1, 1), repeat=5):
        f = [signs[2+v//2] for v in w]
        if sum(u != f[y] for u, y in zip(f, ends)) < len(w)//8:
            continue
        v = 1-F(sum(f), len(f))**2
        m = max(F(sum(u != f[i ^ (1 << j)] for i, u in enumerate(f)), len(f)) for j in range(7))
        d = max(s.bit_count() for s in range(128)
                if sum(u*(-1)**((s & i).bit_count()) for i, u in enumerate(f)))
        ratios.append(d*d*m/v**2)
    assert len(ratios) == 24 and min(ratios) == F(9, 2)


def test_grid_alias_and_central_difference():
    # Ignore the unknown exterior. On each interior window the (r+1)st
    # difference vanishes, including windows straddling zero.
    for r in range(1, 12):
        for j in range(-16, 16-r):
            assert sum((-1)**i*comb(r+1, i)*(2*j+2*i)**r for i in range(r+2)) == 0
    # A discontinuity alone can have low physical degree when few sums occur.
    assert a.grid_attack(*a.table(1, 1, 1), 4)['constants'] == 4


def test_scaling_and_limits():
    limit = (1-exp(-1))/4
    for t in (4, 8, 12, 16, 24, 32):
        full, reduced = (a.scale(t, k) for k in (t, t//2))
        for row in (full, reduced):
            assert float(row['error_bound']) < 1e-8
            assert row['linear_D'] > 1/8
            assert row['linear_V'] >= row['linear_D']-1e-12
        assert int(full['exact_degree']) > int(reduced['exact_degree'])
        assert abs(full['linear_D']-limit) < 1/t
    assert a.odd_order(2, 4, 2) == 5

"""Challenge the two sides of the MATH-026B obstruction."""
from fractions import Fraction as Q
from itertools import product
from math import comb
import importlib.util
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]/'research/parallax'


def load(path):
    spec = importlib.util.spec_from_file_location(path, ROOT/path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


f = load('math026/floor.py')
old = load('math025/audit.py')


def test_signed_quadrature_matches_the_extremizer():
    # Independent lower witness from the earlier exact Krawtchouk solve.
    p = old.optimum(11, old.CONTACTS[11])
    coeff = sum(old.W[x]*p[x]*old.kraw(x, 11) for x in old.GRID)
    weights, r = f.quadrature()
    assert coeff < 0 and r < 0 and all(w*p[x] == abs(w) for w, x in zip(weights, f.NODES))
    assert -coeff/1024 == f.lower() > Q(1, 2)
    assert 441*old.A == f.mean(lambda x: x*f.wave_num(x))/882**21


def test_kernel_data():
    src = (ROOT/'math026/FloorNumbers.lean').read_text()
    d = int(re.search(r'def den : Nat := (\d+)', src)[1])
    ws, _ = f.quadrature()
    values = {}
    for name, sign in [('pos', 1), ('neg', -1)]:
        block = src.split(f'def {name} ')[1].split('def ')[0]
        for w, x in re.findall(r'(\d+)\*(\d+)\^j', block):
            values[int(x)] = Q(sign*int(w), d)
    assert values == dict(zip(f.NODES, ws))


def test_every_allowed_monomial_and_failed_extension():
    # Reconstruct the value at zero. Differences must lose precisely the
    # flag-free and affine powers before disk extrapolation.
    u, v, w = Q(1, 3), Q(3, 7), Q(1, 2)
    for k, j in product(range(13), range(4)):
        if k+4*j > 11:
            continue
        a, b, c = u**j, v**j, w**j
        r = (a, Q(7, 2)*(a-b), 9*a-21*b+12*c)
        assert sum(r) == (j == 0)
        assert all(k <= 11-4*i for i, x in enumerate(r) if x)
    assert 9*u**3-21*v**3+12*w**3 != 0  # cost 12 breaks quadratic reconstruction
    assert sum(f.extrapolation()) < Q(3, 8)
    assert Q(11, 16)**11 / Q(3, 8)**3 < Q(3, 8)
    assert Q(11, 16)**11 / Q(3, 8)**4 > f.lower()  # a fourth expensive block matters


def test_tilt_by_explicit_branches():
    # Enumerate all eight branch patterns at each tilt. The inactive
    # factor and the signed factor must transform differently.
    for t in [Q(1, 2), Q(2, 5), Q(1, 3)]:
        w = (1-t)/(1+t)
        total = 0
        for flags in product([-1, 1], repeat=3):
            x, y, z = flags
            density = (1+w*x)*(1+w*y)*(1+w*z)
            assert density == (1+w)**3*t**flags.count(-1)
            total += density
        assert total == 8


def test_angular_extraction_and_parity_control():
    # Laurent coefficients of cos(phi)^m. Lower orders cannot feed
    # mode 11. A thirteenth-order term would contaminate the test.
    def amplitude(m):
        return Q(2*comb(m, (m-11)//2), 2**m) if m >= 11 and m % 2 else 0
    assert [amplitude(m) for m in range(13)] == [0]*11+[Q(1, 1024), 0]
    assert amplitude(13) != 0

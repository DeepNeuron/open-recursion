"""Independent dense cube checks for the signed layer certificates."""
from fractions import Fraction as Q
from itertools import product
import json
from math import comb
from pathlib import Path

import pytest

from research.parallax.math010 import audit, separation as sep


def test_replay():
    saved = json.loads(Path(audit.__file__).with_name("panel.json").read_text())
    assert audit.run() == saved
    assert len(saved["grids"]) == 49
    assert saved["bases"] == 550000


@pytest.mark.parametrize('n,d', [(2,1),(4,2),(6,3),(7,3),(8,4)])
def test_full_cube(n,d):
    # Check all rows, not a representative selected by symmetry.
    f, v, _, _ = sep.maximum(n,d)
    c, mu, k2 = sep.separate(f,d)
    assert k2 == n*v
    N = 1 << n
    h = [Q(0)]*N
    mass = [mu[x.bit_count()]/comb(n,x.bit_count()) for x in range(N)]
    labels = [f[x.bit_count()] for x in range(N)]
    assert sum(mass) == 1 and min(mass) >= 0
    assert sum(p*y for p,y in zip(mass,labels)) == 0
    rows = [Q(0)]*n
    for s in range(N):
        j = s.bit_count()
        char = [(-1)**((x & s).bit_count()) for x in range(N)]
        coeff = sum(y*a for y,a in zip(labels,char))/N
        if j > d:
            assert coeff == 0
            continue
        h = [y+c[j]*a for y,a in zip(h,char)]
        beta = sum(p*y*a for p,y,a in zip(mass,labels,char))
        for i in range(n):
            if s & (1 << i):
                rows[i] += beta**2/j
    assert all(k2*b == 1 for b in rows)
    assert h == labels


def test_reject_corruption():
    f = [Q(7-2*x,7)**3 for x in range(8)]
    c, mu, value = sep.separate(f,3)
    assert value == Q(1,6) < 7*sep.variance(f)
    with pytest.raises(ArithmeticError, match="margin"):
        sep.verify(f,3,[a/2 for a in c],mu)
    with pytest.raises(ArithmeticError, match="gap"):
        sep.verify(f,3,[a*2 for a in c],mu)
    with pytest.raises(ArithmeticError, match="support"):
        sep.verify(f,3,c,[0, Q(1,2), 0,0,0,0,Q(1,2),0])
    with pytest.raises(ArithmeticError, match="balance"):
        sep.verify(f,3,c,[1]+[0]*7)
    with pytest.raises(ValueError):
        sep.separate(f,2)


def test_independent_quadratic_enumeration():
    # Degree <= 2 on five layers. The Lagrange denominators divide 24.
    # Scan a uniform integer mesh of coefficients with no choice of contacts.
    top = Q(0)
    for a,b in product(range(-24,25),range(-12,13)):
        # Choose the endpoint-compatible slope range on layers x=-2..2.
        for slope in range(-12,13):
            f = [a+slope*x+b*x*x for x in range(-2,3)]
            if max(map(abs,f)) > 24:
                continue
            vals = [f[x.bit_count()] for x in range(16)]
            num = 16*sum(y*y for y in vals)-sum(vals)**2
            top = max(top,Q(num,(24*16)**2))
    assert sep.maximum(4,2)[1] == top


def test_disjoint_exchangeable_groups():
    # Independently evaluate a bounded polynomial of two groups over all vertices.
    # Compare the equal split to the polarization formula one orbit at a time.
    groups = (3,4)
    n = sum(groups)
    f = []
    for xs in product((1,-1),repeat=n):
        a,b = Q(sum(xs[:3]),3), Q(sum(xs[3:]),4)
        f.append((a*a*b+a*b+b)/3)
    levels = {}
    for s in range(1,1 << n):
        c = sum(y*(-1)**((x&s).bit_count()) for x,y in enumerate(f))/(1 << n)
        counts = ((s >> 4).bit_count(), (s & 15).bit_count())
        levels.setdefault(counts, set()).add(c)
    for (a,b), values in levels.items():
        assert len(values) == 1
        coeff, = values
        if not coeff:
            continue
        j = a+b
        assert j <= 3
        orbit = comb(3,a)*comb(4,b)
        for size, count in zip(groups,(a,b)):
            if not count:
                continue
            row = Q(count, j*comb(j,a))*(coeff*orbit)**2
            charge = size*Q(count,j)*orbit*coeff**2
            assert charge*2**(j-1) <= (1,1,2,6)[j]*row

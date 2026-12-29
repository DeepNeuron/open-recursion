"""Small-cube attacks independent of the change-of-basis code in audit.py."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.math009 import audit


def test_panel():
    expected = json.loads(Path(audit.__file__).with_name("panel.json").read_text())
    assert json.loads(json.dumps(audit.run())) == expected
    assert expected["ternary"]["tables"] == 1104
    assert expected["balanced"]["tables"] == 12870


def test_corrupted_transform(monkeypatch):
    transform = audit.walsh

    def corrupted(values):
        out = transform(values)
        out[1] += 1
        return out

    monkeypatch.setattr(audit, "walsh", corrupted)
    with pytest.raises(ArithmeticError, match="variance"):
        audit.recursive(1)


@pytest.mark.parametrize("n", [4, 5, 6, 8])
def test_selector(n):
    # First n-2 bits are the long branch. Last bit is the short one.
    cube = list(product((1, -1), repeat=n))
    table = {}
    for x in cube:
        p = 1
        for bit in x[:-2]:
            p *= bit
        table[x] = x[-1] if x[-2] == 1 else p
    assert sum(table.values()) == 0
    N = len(cube)
    probs = {}
    flips = [0]*n
    for x, y in table.items():
        change = [int(table[x[:i]+(-x[i],)+x[i+1:]] != y) for i in range(n)]
        flips = [a+b for a,b in zip(flips, change)]
        probs[x] = F(2*(n-sum(change)), n*N)
    assert flips == [N//2]*n
    assert min(probs.values()) > 0 and sum(probs.values()) == 1
    row = 0
    for mask in product((0, 1), repeat=n):
        values = {}
        for x, y in table.items():
            for z, take in zip(x, mask):
                if take:
                    y *= z
            values[x] = y
        k = sum(mask)
        beta = sum(probs[x]*z for x,z in values.items())
        assert beta == F(2*(n-k), n*N)*sum(values.values())
        if mask[-1]:
            row += beta**2 / k
    assert 2*row == 2*(1-F(1,n))**2 + (1-F(2,n))**2
    if n == 4:
        assert 2*row == F(11, 8)


def test_cubic_extension():
    # Direct check of the proposed probability vector, without Walsh inversion.
    f = (-1, -1, -1, 1, 1, 0, 0, 1)
    nu = (5, 2, 2, 1, 3, 0, 0, 5)
    assert sum(nu) == 18 and sum(f) == 0
    row = 0
    for s in range(7):
        values = [z*(-1)**((x & s).bit_count()) for x,z in enumerate(f)]
        k = s.bit_count()
        beta = F(sum(a*b for a,b in zip(values, nu)), 18)
        assert beta == F(3-k, 9)*sum(values)
        if s & 4:
            row += beta**2 / k
    assert row*F(3, 4)**2/F(3, 8) == F(34, 27)
    assert audit.contacts(f, [1,2,4], True)[2] == F(34, 27)


@pytest.mark.parametrize("m", [3, 4, 5, 6])
def test_unique_price(m):
    # Switch to y when the first selector is positive, except at all plus.
    N = 1 << (m+2)
    table = []
    for x in range(N):
        selectors = x >> 2
        short = selectors != 0 and not (selectors & 1)
        table.append(1-2*bool(x & (2 if short else 1)))
    p = F(1, 2)+F(1, 2**m)
    assert sum(table) == 0
    flip_counts = [sum(y != table[j ^ (1 << i)] for j,y in enumerate(table))
                   for i in range(m+2)]
    assert F(flip_counts[0], N) == p
    assert max(flip_counts[1:])*2 <= N
    probs = [(2-F(y != table[j ^ 1])/p)/N for j,y in enumerate(table)]
    assert min(probs) > 0 and sum(probs) == 1
    for s in range(N):
        values = [y*(-1)**((s & j).bit_count()) for j,y in enumerate(table)]
        beta = sum(a*b for a,b in zip(values, probs))
        assert beta == (2-F(s & 1)/p)*F(sum(values), N)
        if s in (2, 6):
            assert beta == 2*(1-p)
    assert 6*(1-p)**2 / p >= F(27, 20)

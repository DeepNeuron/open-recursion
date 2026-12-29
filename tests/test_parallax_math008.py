"""Replay and direct small-cube controls for the written attacks."""
from fractions import Fraction as F
from itertools import product
import json
from math import prod
from pathlib import Path

import pytest

from research.parallax.math008 import audit


def test_panel():
    expected = json.loads(Path(audit.__file__).with_name("panel.json").read_text())
    assert audit.run() == expected
    assert sum(row['layers'] for row in expected['challenges']) == 29856


def test_bad_wave_detected(monkeypatch):
    monkeypatch.setattr(audit, "imaginary", lambda u, n, d: u**d)
    with pytest.raises(ArithmeticError, match="wave"):
        audit.case(3, 9)


def direct(table):
    n = len(table).bit_length()-1
    assert sum(table) == 0
    variance = F(sum(x*x for x in table), len(table))
    influences = [F(sum((x-table[j ^ (1 << i)])**2 for j, x in enumerate(table)),
                    4*len(table)) for i in range(n)]
    return variance, influences


def test_tilt_on_all_nine_bit_vertices():
    n = 9
    m = [F(n-2*x.bit_count(), n) for x in range(1 << n)]
    f = [3*u-4*u**3 for u in m]
    g = [x+u/32 for x, u in zip(f, m)]
    V, I = direct(f)
    W, J = direct(g)
    assert max(map(abs, g)) <= 1
    assert len(set(I)) == len(set(J)) == 1
    assert max(J)/W**2 < max(I)/V**2
    assert 9*max(J)/W**2 == F(audit.case(3, n)["tilted_ratio"])


@pytest.mark.parametrize("d,blocks", [(2, 2), (3, 2), (2, 4)])
def test_contact_and_second_order_escape(d, blocks):
    n = d*blocks
    tables = {}
    for t in [F(0), F(1, 2), F(1)]:
        vals = []
        for x in product((1, -1), repeat=n):
            pairs = []
            for start in range(0, n, 2*d):
                a, b = x[start:start+d], x[start+d:start+2*d]
                u, v = prod(a), prod(b)
                w = a[0]*prod(b[1:])
                pairs.append(u+v+t*w*(1-u*v))
            vals.append(sum(pairs)/blocks)
        assert max(map(abs, vals)) == 1
        V, I = direct(vals)
        assert V == (1+t*t)/blocks
        assert I == [(1+t*t)/blocks**2]*n
        tables[t] = vals
    f = tables[0]
    contacts = [j for j, v in enumerate(f) if abs(v) == 1]
    assert all(f[j] == tables[1][j] for j in contacts)
    for s in range(1 << n):
        if s.bit_count() > d:
            continue
        signed = [v*(-1)**((s & j).bit_count()) for j, v in enumerate(f)]
        assert sum(signed[j] for j in contacts)/len(contacts) == blocks*sum(signed)/len(f)


def test_rank_obstruction_supplies_a_descent_direction():
    from research.parallax.math008.rank import character, screen
    f = [F(character(x, 3)+character(x, 12), 2) for x in range(16)]
    result = screen(f, [9, 6], 2)
    assert result["nullity"] == result["overlap"] == 1
    assert result["rejected"]
    g = [x+y/2 for x, y in zip(f, result["direction"])]
    assert max(map(abs, g)) == 1
    V, I = direct(f)
    W, J = direct(g)
    assert 2*max(J)*V**2 == max(I)*W**2
    assert not screen(f, [3, 12], 2)["rejected"]
    with pytest.raises(ValueError):
        screen(f, [9, 9], 2)

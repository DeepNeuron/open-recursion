from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.math013 import audit, compress as c, hierarchy as h


def test_panel():
    assert audit.audit() == json.loads(Path(audit.__file__).with_name("panel.json").read_text())


def test_moments_and_invalid():
    for j in range(3):
        assert sum(Q(w, h.P)*Q(k, 4)**(2*j) for k, w in h.MIX) == Q(1, j+1)
    with pytest.raises(ValueError):
        h.experiment([0]*7, 'abs')
    with pytest.raises(ValueError):
        h.experiment([0]*8, 'square')
    with pytest.raises(ValueError):
        audit.deep(2)


def check_basis(table):
    idx, coeff, win = c.compress(table)
    for j, co in enumerate(coeff):
        assert len(co) == len(idx) and all(abs(q) <= 1 for q in co)
        for row in table:
            assert sum(row[k]*a for k, a in zip(idx, co)) == row[j]
    trace = sum(row[i] for i, row in enumerate(table))
    if win is None:
        assert not idx and all(not any(row) for row in table)
    else:
        assert win in idx and trace <= len(idx)*sum(row[win] for row in table)
    return len(idx)


def test_all_three_by_three_binary_tables():
    for entries in product((0, 1), repeat=9):
        table = [entries[i:i+3] for i in (0, 3, 6)]
        a, b, d = table
        det = sum(a[i]*(b[i-2]*d[i-1]-b[i-1]*d[i-2]) for i in range(3))
        assert (check_basis(table) == 3) == bool(det)


def test_strict_replacement():
    table = [[1, 0, 2], [0, 1, 2], [0, 0, 0]]
    assert check_basis(table) == 2
    assert c.compress(table)[2] == 2


def test_disjoint_pairs_and_fixed_replay():
    for m in range(1, 6):
        spectrum = {3 << (2*k): Q(1, m) for k in range(m)}
        policy = {1 << i: 1 << (i ^ 1) for i in range(2*m)}
        labels, table = c.replay(spectrum, policy)
        assert labels == sorted(policy)
        assert check_basis(table) == 2*m
        assert c.menu_value(table, list(range(m))) == Q(1, 2)
        assert all(table[i][i] == sum(table[i]) == Q(1, 2*m) for i in range(2*m))


def test_constant_list_and_outside_only():
    spec = {0: 2, 1: 1, 3: -1, 7: 2}
    labels, a = c.replay(spec, {1: 1, 2: 1, 4: 1})
    assert labels == [1] and a == [[(Q(1, 2)+Q(8, 3))/6]]
    assert c.replay(spec, {1: 7, 2: 7, 4: 7})[1] == [[0]]


def test_invalid_replay():
    for bad in ([], [[1, 2]], [[-1]]):
        with pytest.raises(ValueError):
            c.compress(bad)
    for spec, policy in [({0: 1}, {}), ({1: 1}, {}), ({1: 1}, {1: -1})]:
        with pytest.raises(ValueError):
            c.replay(spec, policy)

from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

import pytest

from research.parallax.math012 import audit, controllers as c


def test_registration():
    assert audit.audit() == json.loads(Path(audit.__file__).with_name("panel.json").read_text())


def test_one_pair():
    e = c.raw_edges({0: 1, 1: 1, 3: -1})
    assert c.scores(e, 3) == (1, 0)
    assert c.conditional(e, 0, 3) == F(1, 4)
    assert c.discover(e, 2) == (3, 2, 1, F(1, 2))


def test_parity():
    e = c.raw_edges({15: F(1, 3)})
    assert c.scores(e, 1) == (F(1, 12), F(1, 12))
    assert c.discover(e, 0) == (0, 0, 0, 0)
    assert c.discover({}, 1) == (0, 0, 0, 0)


def test_directed_fields():
    # Non-symmetric weights, including many-to-one controllers.
    for weights in product(range(3), repeat=5):
        e = dict(zip([(1, 2), (1, 6), (2, 4), (4, 3), (4, 1)], weights))
        for b in range(8):
            assert c.conditional(e, 0, b) == sum(
                c.scores(e, f)[1] for f in range(8) if f & b == f
            ) / (1 << b.bit_count())
        for k in range(4):
            best = max(c.scores(e, b)[0] for b in range(8) if b.bit_count() <= k)
            b, sub, covered, cut = c.discover(e, k)
            assert sub & b == sub and b.bit_count() <= k
            assert cut == c.scores(e, sub)[1]
            assert 4*cut >= covered and 2*covered >= best


def test_dense_quadratic():
    for n in range(2, 9):
        e = c.raw_edges({(1 << i) | (1 << j): F(2, n*(n-1))
                         for i in range(n) for j in range(i)})
        total = c.scores(e, (1 << n)-1)[0]
        assert max(c.scores(e, b)[1] for b in range(1 << n)) == (
            total * (n*n//4) / (n*(n-1)))


def test_invalid_data():
    for edge in [(1, 3), (3, 4), (1, 0)]:
        with pytest.raises(ValueError):
            c.discover({edge: 1}, 2)
    with pytest.raises(ValueError):
        c.discover({(1, 2): -1}, 1)
    with pytest.raises(ValueError):
        c.discover({}, -1)

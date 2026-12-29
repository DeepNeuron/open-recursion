from fractions import Fraction as F
import json
from pathlib import Path

from research.parallax.math004 import audit as a, transport


def test_frozen_panel_replay():
    data = a.run()
    assert data == json.loads(Path(a.__file__).with_name('panel.json').read_text())
    assert data['counts']['cases'] == 256*9


def test_raw_triangle_and_capacity_failure():
    # A singleton mode is claimed twice. A pair mode is claimed once.
    for s, factor in ((1, 1), (3, F(1, 2)), (7, 0)):
        f = [a.character(s, x) for x in a.X]
        g = [a.direct(f, i, j, 0) for i, j in a.PAIRS]
        h = [sum(vals)/2 for vals in zip(*g)]
        assert h == [factor*y for y in f]
        assert sum(a.inner(z, z) for z in g) == 2*factor


def test_signed_projection_can_create_first_bit_energy():
    f = [a.character(2, x) for x in a.X]
    h = [sum(vals)/2 for vals in zip(*(a.direct(f, i, j, 1) for i, j in a.PAIRS))]
    r = [x-y for x, y in zip(f, h)]
    assert a.inner(h, r, (1,)) == -F(1, 16)
    assert a.inner(h, r) == F(1, 8)


def test_power_depends_on_pairing():
    rows = transport.run()
    flows = [F(r['flow']) for r in rows]
    for i, row in enumerate(rows):
        assert F(row['change']) == F(row['work']) - F(row['loss'])
        assert flows[i] != flows[-1-i]
        assert F(row['reversed_residual']) != 0

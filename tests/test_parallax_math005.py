from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from research.parallax.math005 import audit as a


def test_fresh_replication():
    out = a.run()
    assert out == json.loads(Path(a.__file__).with_name('panel.json').read_text())
    assert out['rotations']['held_out'] == 54*496
    assert len(out['cases']) == 10


def test_grouped_blind_spot_and_sign():
    for h in (-1, 1):
        for j, k in product(range(6), range(4)):
            for w in ['A'*j+'B'*k, 'B'*k+'A'*j]:
                x, y, z = a.endpoint(w, h)
                assert x*y == 0 and 3*x*x+3*y*y+z*z == 1
        x, y, z = a.endpoint('ABA', h)
        assert 3*x*y == h*F(3, 8)
        assert a.endpoint('ABA', h, True) == (F(1, 4), 0, F(1, 4))


def test_small_cube_against_direct_bit_flips():
    # Four signed copies of the two-bit seed and k=3.
    def value(x):
        seed = [1-2*int(((x >> j) & 3) == 3) for j in range(0, 8, 2)]
        t = F(seed[0]+seed[1]-seed[2]-seed[3], 8)
        return 3*t-4*t**3
    cube = range(256)
    f = list(map(value, cube))
    v = sum(t*t for t in f)/256
    b = sum((sum(f[i::4])/64)**2 for i in range(4))
    m = max(sum((f[x]-f[x ^ (1 << j)])**2 for x in cube)/1024 for j in range(8))
    assert (v, b, m) == a.walk(4, 4, 3) == a.convolution(4, 4, 3)


def test_signed_chebyshev_recursion():
    for k, t in product(range(1, 20, 2), range(-8, 9)):
        num = a.recurrence(t, 16, k)
        assert num == a.sine_num(t, 16, k)
        s, z = F(num, 16**k), F(k*t, 16)
        assert s*s <= min(z*z, 1)
        assert z*s >= z*z-z**4/6

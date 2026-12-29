from fractions import Fraction as F
import json
from pathlib import Path

from research.parallax.math003 import audit as a, examples as ex


def test_replay():
    assert a.run() == json.loads(Path(a.__file__).with_name('panel.json').read_text())


def test_stopped_case_in_common_units():
    f = (-1, -1, -1, 1)
    peak, v, C = a.component(f, 3)
    assert (peak, v, C) == (6, 12, F(9, 14))
    M = F(1, 2)
    assert (v/16)**2 <= 16*M*C


def test_total_and_first_bit_are_different_claims():
    f = [-1, -1, 1, 1]
    scale, p = a.sphere(f, 0)
    r = [scale*x-y for x, y in zip(f, p)]
    assert a.energy([scale*x for x in f]) == (64, 64, 0)
    assert a.energy(p) == a.energy(r) == (32, 32, 16)


def test_rare_blocks_and_best_projection():
    for k, m in [(2, 2), (3, 3)]:
        N = 1 << (k*m)
        mask = (1 << k)-1
        f = [sum(((x >> (j*k)) & mask) == 0 for j in range(m)) for x in range(N)]
        e = ex.rare_blocks(k, m)
        assert e['variance'] == F(a.energy(f)[0], (m*N)**2)
        assert e['influence'] == F(a.energy(f)[2], 4*N*m*m)
        assert e['kept_fraction'] == max(
            F(a.energy(p)[0], scale**2*a.energy(f)[0])
            for scale, p in (a.sphere(f, z) for z in range(N)))


def test_selector_energies_and_degree():
    # s=1, bit order data (8), address (3), gates (4), tag (1).
    values = []
    for x in range(1 << 16):
        address = (x >> 8) & 7
        value = (-1)**(((x >> address) ^ (x >> 15)) & 1)
        values.append(0 if (x >> 11) & 15 else value)
    w = a.walsh(values)
    h = ex.selector(1)
    assert max(j.bit_count() for j, t in enumerate(w) if t) == h['degree']
    for i, key in enumerate(['data']*8 + ['address']*3 + ['gate']*4 + ['tag']):
        assert F(sum(t*t for j, t in enumerate(w) if j >> i & 1), 2**32) == h[key]


def test_two_diagnostics_fail_but_blocks_recover_influence():
    e = ex.rare_blocks(32, 1024)
    assert e['kept_fraction'] < F(1, 1000)
    assert e['slice_kurtosis_lower'] > 16000
    assert F(1, 17) < e['certified_fraction'] < F(1, 16)

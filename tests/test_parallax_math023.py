"""Physical-coordinate cross-checks of the rerouting and projection claims."""
from fractions import Fraction as Q
import importlib.util
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math023'
SPEC = importlib.util.spec_from_file_location('localization_audit', ROOT/'audit.py')
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def test_panel():
    assert a.run() == json.loads((ROOT/'panel.json').read_text())


def roles(c):
    l, r = (c >> 1) & 1, (c >> 2) & 1
    order = (l, 2+r, 1-l, 3-r)
    return order if not c & 1 else (order[1], order[0], order[3], order[2])


def orbit_energy(f, flips, count):
    # Values are indexed by actual switches and actual data. Each slice
    # is centered by its own mean before comparing different switches.
    centered = [[16*u-sum(row) for u in row] for row in f]
    e = g = w = 0
    for c, row in enumerate(centered):
        e += sum(v*v for v in row)
        winners = sum(1 << j for j in roles(c)[:count])
        for y, v in enumerate(row):
            fixed = [z for z in range(16) if not (z ^ y) & winners]
            g += Q(sum(row[z] for z in fixed), len(fixed))**2
            avg = Q(sum(centered[c ^ s][y] for s in flips), len(flips))
            w += (v-avg)**2
    return tuple(Q(z, 128) for z in (e, g, w))


def test_physical_replay():
    rng = random.Random(3523)
    for _ in range(40):
        lookup = [rng.choice((-1, 1)) for _ in range(16)]
        f = [[lookup[sum(((y >> j) & 1) << i for i, j in enumerate(roles(c)))]
              for y in range(16)] for c in range(8)]
        e, g, _, _, _ = a.stats(lookup)
        for (cut, group), flips in zip(a.CASES, ((0, 1), (0, 1, 6, 7), (0, 6)), strict=True):
            assert orbit_energy(f, flips, 1 << cut) == (e, g[cut], a.orbit_cost(lookup, group))


def test_unrestricted_tables_and_control_offsets():
    rng = random.Random(23)
    for _ in range(24):
        f = [[rng.randint(-4, 4) for _ in range(16)] for _ in range(8)]
        shifted = [[c+v for v in row] for c, row in enumerate(f)]
        for flips, count in (((0, 1), 1), ((0, 1, 6, 7), 1), ((0, 6), 2)):
            e, g, w = orbit_energy(f, flips, count)
            assert (e, g, w) == orbit_energy(shifted, flips, count)
            a.check(e, g, w, len(flips))
            bound = sum((v-f[c ^ (1 << j)][y])**2
                        for c, row in enumerate(f) for y, v in enumerate(row)
                        for j in range(3) if max(flips) >> j & 1)
            assert w <= Q(bound, 2)  # 256/(4*128)


def test_every_intermediate_point_can_be_tight():
    # Focus weight 1 on the winner and weight b on each other leaf.
    # This is a bounded function after dividing by 1+3b.
    for b in (Q(0), Q(1, 5), Q(1, 2), Q(1)):
        f = [[sum((1 if j == roles(c)[0] else b)*(1-2*((y >> j) & 1))
                  for j in range(4))/(1+3*b) for y in range(16)] for c in range(8)]
        e, g, w = orbit_energy(f, (0, 1, 6, 7), 1)
        assert a.check(e, g, w, 4)


def test_reroutes_have_disjoint_winners():
    for c in range(128):
        for j in range(3):
            for r in range(1, 4-j):
                seen = set()
                for mask in range(1 << r):
                    leaves = set()
                    for node in range((1 << j)-1, (2 << j)-1):
                        v = node
                        for depth in range(j, 3):
                            v = 2*v+1+(((c >> v) ^ (mask >> (depth-j))) & 1)
                        leaves.add(v)
                    assert len(leaves) == 1 << j and not seen & leaves
                    seen.update(leaves)


def test_approximation_must_charge_asymmetry():
    # A sign-difference is orthogonal to every function of the pair sum.
    vals = [((y >> 2) & 1)-((y >> 3) & 1) for y in range(16)]
    for k in range(4):
        for s in range(3):
            assert sum(v for i, v in enumerate(vals)
                       if i % 4 == k and (i >> 2).bit_count() == s) == 0
    assert sum(x*x for x in vals) == 8

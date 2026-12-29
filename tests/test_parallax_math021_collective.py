"""Alternative checks of the spectral comparison and scale construction."""
from fractions import Fraction as Q
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'research/parallax/math021'
SPEC = importlib.util.spec_from_file_location('collective', ROOT/'collective.py')
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)


def test_collective_panel():
    assert a.run() == json.loads((ROOT/'collective.json').read_text())


def test_dyadic_capacity():
    for h in range(16, 150):
        for t in range(2, h//2+1):
            r = a.bounds(h, t)
            assert r['feasible'] and r['bound_approx'] > 3/32
            assert r['reads']*r['rounds'] <= 11*(h+1)**2


def test_sparse_signals_with_spare_coordinates():
    # Split on the high bit. On each half flip a different low bit.
    # Five bits, k=4. Masks also use the two unqueried spectators.
    from itertools import product
    masks = (1, 17, 2, 18, 5, 21, 10, 26)
    chars = {s: [(-1)**((x & s).bit_count()) for x in range(32)] for s in masks}
    worst = Q(0)
    for coeff in product((-1, 0, 1), repeat=len(masks)):
        c = {s: v for s, v in zip(masks, coeff) if v}
        if not c:
            continue
        # Direct squared response and best fixed parity in Walsh units.
        score = Q(sum(sum(v*(chars[s][x]-chars[s][x ^ (1+(x >> 4))])
                          for s, v in c.items())**2 for x in range(32)), 128)
        fixed = max(sum(v*v for s, v in c.items() if (s & y).bit_count() % 2)
                    for y in range(31))
        worst = max(worst, score/fixed)
        assert score <= 4*fixed
    assert worst == 1


def test_round_charge_is_necessary():
    # Direct enumeration of the height-two linear vote readout.
    vals = [sum(z*(-1)**(x >> (i+3) & 1) for i, z in enumerate(a.votes(x, 4)))
            for x in range(128)]
    def score(perm):
        return Q(sum((v-vals[perm(x)])**2 for x, v in enumerate(vals)), 512)
    routed = score(lambda x: x ^ (1 << a.leaf(x, 0, 4)))
    best = max(score(lambda x: x ^ f) for f in range(128) if f.bit_count() <= 3)
    assert routed == 9 and best == Q(15, 2)
    # For growing height the analytic ratio m/(3-2/N) diverges.
    assert 13 > 4*(3-Q(2, 2**12))


def test_removing_freshness_breaks_the_comparison():
    # Reflect the weight layer with the minimum number of changes,
    # chosen uniformly among majority positions. Endpoint is uniform.
    # n=25, E|S| <= 5. Claiming one round with only changed sites
    # would give 25 <= 4*5 for the unnormalized sum.
    from math import comb
    n = 25
    reads = Q(sum(comb(n, j)*abs(2*j-n) for j in range(n+1)), 2**n)
    assert 4*a.ceil(reads) < n


def test_bottom_up_recursion():
    spec = importlib.util.spec_from_file_location('coarse', ROOT/'coarse.py')
    coarse = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(coarse)
    panel = json.loads((ROOT/'collective.json').read_text())
    for row in panel['cubes']:
        d, v = coarse.moments(row['h'], row['t'], row['q'])
        assert abs(d-row['ABAB']) < 1e-10 and abs(v-row['V']) < 1e-10
    for row in panel['bounds']:
        d, v = coarse.moments(row['h'], row['t'], row['q'])
        assert row['bound_approx']-1e-9 <= d <= v+1e-12
    for h in range(2, 20):
        d, v = coarse.moments(h, 1, 0)
        assert abs(d) < 1e-12 and v > 0
    # A non-dyadic prefix. Average over all 32,768 control settings
    # directly, integrating the data analytically to avoid a 31-bit cube.
    from math import cos, fsum, pi, prod
    scores = []
    for x in range(1 << 15):
        moved = {a.leaf(x, j, 16)-15 for j in range(7, 13)}
        factors = [cos(pi*z/5) for z in a.votes(x, 16)]
        c = prod(factors[i] for i in moved)
        r = prod(v for i, v in enumerate(factors) if i not in moved)
        scores.append((1-c)*(1+r)/4)
    assert abs(coarse.moments(4, 1, 3)[0]-fsum(scores)/len(scores)) < 1e-10

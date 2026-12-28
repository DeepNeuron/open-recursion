"""MATH-031. Exact integer and rational checks, without an optimizer."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from math import comb, factorial, prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
N = 441
UNIT = 10**14


def load(number):
    spec = spec_from_file_location('m'+str(number), HERE.parent/f'math0{number}/audit.py')
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


joint, layers = load(29), load(30)
P, K = joint.P, joint.cost
wave = joint.old
profiles = joint.profiles
allowed = [a for h in range(1, 14, 2) for a in profiles(h) if 6*h+K(a) <= 81]
# These are private module instances. Reuse the character arithmetic only.
joint.ALLOWED = allowed
layers.HIGH = allowed
layers.LOW = []


def read(name):
    return json.loads((HERE/(name+'.json')).read_text())


def weights():
    return {tuple(a): Q(w, UNIT) for a, w in read('lift')}


def needed():
    f = wave.phase.f
    b = f.mean(lambda s: s*f.wave_num(s))/(2*N)**21
    assert b == N*wave.a.A
    w, _ = f.quadrature()

    def gain(d):
        return abs(2**(d-1)*sum(c*layers.char(N, s, d)
                                for c, s in zip(w, f.NODES))/comb(N, d))

    leak = Q(13, 24)**39 * sum(12**j for j in range(4))
    assert leak < Q(8, 10**8)
    threshold = (b-sum(map(abs, w))-gain(13)*leak)/gain(11)
    assert threshold > Q(52406, 10**5)
    return threshold


def single(a):
    n = [40*d for d in a]
    n[a.index(max(a))] += 1
    # Integer nodes only. Trigonometry chooses the grid, never the bound.
    from math import cos, pi
    grids = [[m-2*round(m*(1-cos(pi*j/r))/2) for j in range(r+1)]
             if r else [m % 2] for m, r in zip(n, a)]
    return [[a], [], n, grids, 1, []]


def ideal(a):
    """One-profile Chebyshev construction at its worst real population."""
    nz = sum(d > 0 for d in a)
    return joint.UNIT * joint.probability_factor(a) * Q(11, N)**11 * Q(
        2**(11-nz), prod(d**d for d in a))


def cover(rows):
    assert len(rows) == 24
    assert sorted(tuple(a) for row in rows for a in row[0]) == [
        a for a in profiles(11) if 14 <= K(a) <= 15]
    return [joint.rule(row) for row in rows]


def logical():
    # L_r is the sum of the logical order-r sign coefficients.
    levels = {1: N*wave.a.A, 3: Q(-168881816116, 10**9), 5: Q(860820848089, 10**9),
              7: Q(-1789384853045, 10**9), 9: Q(1625854986880, 10**9),
              11: -1024*Q(5241, 10000)}
    peak = max(abs(sum(c*layers.char(N, x, r)/comb(N, r) for r, c in levels.items()))
               for x in range(-N, N+1, 2))
    assert peak < 1
    return levels, peak


def old_peak(v, levels):
    # Include all lower terms of the actual lift, including nine type-3 sites.
    def coeff(a):
        d = sum(a)
        if d < 11:
            return levels[d]/comb(N, d)
        return -v[a]/layers.target(a) if a in v else Q(0)

    coeffs = list(map(coeff, allowed))
    values = []
    for _, *data in layers.rows():
        gains, _ = layers.evaluate(data)
        values.append(sum(x*y for x, y in zip(gains, coeffs)))
    assert len(values) == 269
    return max(map(abs, values))


def common_peak(v, m=32):
    """A size-m subsample bounds all 441-block populations simultaneously."""
    den = comb(m, 11)
    multipliers = {}
    for a, t in v.items():
        factors = prod(factorial(d) for d in a)
        multipliers[a] = t * Q(8**11*factors, factorial(11)*joint.probability_factor(a))
    # Common denominator avoids hundreds of thousands of fraction additions.
    from math import lcm
    scale = lcm(*(u.denominator for u in multipliers.values()))
    coeffs = [(a, int(z*scale)) for a, z in multipliers.items()]
    bins = [[comb(n, r) for r in range(12)] for n in range(m+1)]
    peak = max(sum(c*bins[i][a]*bins[j][b]*bins[k][d]*bins[l][e]
                   for (a, b, d, e), c in coeffs) for i, j, k, l in profiles(m))
    return Q(peak, scale*den)


def run():
    assert len(allowed) == 588
    need = needed()
    rows = read('pairs')
    costs = cover(rows)
    assert sum(costs) < Q(519564, 10**6)
    top = [a for a in profiles(11) if K(a) == 15]
    assert len(top) == 21
    separate = sum(joint.rule(single(a)) for a in top)
    assert separate < Q(360471, 10**6)
    v = weights()
    assert len(read('lift')) == len(v) == 60
    assert sorted(v) == [a for a in profiles(11) if 13 <= K(a) <= 15]
    assert all(0 < x < ideal(a) for a, x in v.items())
    levels, peak = logical()
    assert sum(v.values()) == -levels[11]/1024
    left = sum(x for a, x in v.items() if K(a) == 13)
    assert Q(4496, 10**6) < left < Q(4542, 10**6)
    prior = old_peak(v, levels)
    common = common_peak(v)
    assert prior < Q(96, 100) and common < Q(86, 100)
    ratios = [sum(v[tuple(a)] for a in row[0])/c for row, c in zip(rows, costs)]
    assert max(ratios) < 1
    challenge = read('challenge')
    amount = sum(v[tuple(a)] for a in challenge[0])
    cap = joint.rule(challenge)
    assert amount > Q(49002, 10**6) and cap < Q(46495, 10**6)
    second = read('transfer')
    spare = joint.rule(second) - sum(v[tuple(a)] for a in second[0])
    assert not set(map(tuple, challenge[0])).intersection(map(tuple, second[0]))
    assert spare > 0 and amount-cap-spare > Q(42887, 10**9)
    assert sum(levels[r] for r in levels if r < 11) > 500
    for label, value in [('required', need), ('K=15', separate), ('K=14,15', sum(costs)),
                         ('logical peak', peak), ('common phase bound', common),
                         ('old rows', prior), ('new rows', max(ratios)),
                         ('K=13 control', left), ('challenge', amount/cap),
                         ('four-profile deficit', amount-cap-spare)]:
        print(f'{label} {float(value):.12g}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()

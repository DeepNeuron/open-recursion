"""Integer character sums and rational evaluation rules. No search dependencies."""
from fractions import Fraction as Q
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from math import comb, factorial, prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location('transport', HERE.parent/'math028/audit.py')
old = module_from_spec(spec)
spec.loader.exec_module(old)
N, FALL, P = old.N, old.FALL, old.PROB
UNIT = Q(FALL, 1024*8**11)
RANGES = {'outer': (13, 14), 'high': (11, 14), 'low': (3, 10)}


def cost(a):
    return sum(i*r for i, r in enumerate(a))


def profiles(h):
    for i in range(h+1):
        for j in range(h-i+1):
            for k in range(h-i-j+1):
                yield i, j, k, h-i-j-k


ALLOWED = [a for h in range(1, 14, 2) for a in profiles(h) if 6*h+cost(a) <= 80]


def load(name):
    return json.loads((HERE/(name+'.json')).read_text())


@cache
def char(n, x, r):
    """Monic r! K_r^(n)(x) by the number of negative signs selected."""
    assert abs(x) <= n and (n+x) % 2 == 0
    return factorial(r)*sum((-1)**t*comb((n-x)//2, t)*comb((n+x)//2, r-t)
                            for t in range(r+1))


def probability_factor(a):
    return prod(p**r for p, r in zip(P, a))


def rule(data):
    """Test the entire action in the character basis, including order 13."""
    group, pair, counts, grids, den, obs = data
    group = {tuple(a) for a in group}
    a = min(group)
    assert len(counts) == len(grids) == 4 and sum(counts) == N and den > 0
    assert all(0 <= r <= n for b in group for n, r in zip(counts, b))
    assert not pair or (len(pair) == 2 and 0 <= pair[0] < pair[1] < 4)
    norm = UNIT
    direct = {}
    for k, (n, grid) in enumerate(zip(counts, grids)):
        if k in pair:
            assert not grid
            continue
        assert all(b[k] == a[k] for b in group)
        assert len(set(grid)) == len(grid) == a[k]+1
        weights = [Q(P[k]**a[k], prod(x-y for y in grid if x != y)) for x in grid]
        norm *= sum(map(abs, weights))
        direct[k] = [sum(w*char(n, x, r) for w, x in zip(weights, grid))
                     for r in range(14)]
    if pair:
        i, j = pair
        norm *= Q(sum(abs(w) for x, y, w in obs), den)
        parity = (a[i]+a[j]) % 2
    else:
        assert den == 1 and not obs and len(group) == 1

    @cache
    def response(r, s):
        if (r+s) % 2 != parity:
            return 0
        return Q(sum(w*char(counts[i], x, r)*char(counts[j], y, s)
                     for x, y, w in obs), den)

    for b in ALLOWED:
        z = prod(values[b[k]] for k, values in direct.items())
        if z and pair:
            z *= response(b[i], b[j])
        assert z == (probability_factor(b) if b in group else 0), (a, b)
    return norm


def check(name, rows):
    lo, hi = RANGES[name]
    want = [a for a in profiles(11) if lo <= cost(a) <= hi]
    assert sorted(tuple(a) for row in rows for a in row[0]) == sorted(want)
    return sum(map(rule, rows))


def light():
    # Combine the signed leakage terms BEFORE taking absolute values.
    xs = [Q(w, 100) for w in (56, 76, 88, 96)]
    weights = [prod(y/(y-x) for y in xs if y != x) for x in xs]
    for j in range(4):
        assert sum(c*x**j for x, c in zip(xs, weights)) == (j == 0)
    a = sum(c*(1+x)**6 for x, c in zip(xs, weights))
    b = sum(c*(1+x)**4*(1-x)**2 for x, c in zip(xs, weights))
    noise = sum(abs(c)*((1+x)/(1-x))**j/(1+x)**33
                for x, c in zip(xs, weights) for j in range(3))
    assert abs(a) < 14 and abs(b) < 4 and noise < Q(295, 10**6)
    total = noise+(abs(a)*(13+12*128+23*4096)+abs(b)*8192)/2**39
    assert total < Q(3, 10000)
    return total


def tension():
    a, b = (2, 4, 5, 0), (2, 5, 4, 0)
    pair = next(r for r in load('outer') if r[0] == [list(a), list(b)])
    bound = rule(pair)
    # Minimum Chebyshev amplitude capacity over all real population sizes.
    attainable = UNIT*probability_factor(a)*2**8/prod(
        Q(r*N, 11)**r for r in a if r)
    assert attainable > Q(1, 25) and bound < Q(69, 1000) < Q(2, 25)
    return attainable, bound


def run():
    limit = old.threshold()
    separate = sum(old.bounds(json.loads((old.HERE/'nodes.json').read_text())).values())
    outer, high, low = (check(k, load(k)) for k in RANGES)
    assert outer < Q(3833, 10000) < separate
    assert high < Q(4727, 10000) and low < Q(405, 10000)
    tiny = light()
    gap = limit-high-low-tiny
    assert gap > Q(1, 100)
    cap, pair = tension()
    for name, val in [('old outer sum', separate), ('joint outer', outer),
                      ('K <= 12 needed', limit-outer), ('joint high', high),
                      ('K <= 10 needed', limit-high), ('low sampled', low),
                      ('light phase bound', tiny), ('inactive flag variation needed', gap),
                      ('single capacity floor', cap), ('pair ceiling', pair)]:
        print(f'{name} {float(val):.10f}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()

"""Exact checks for the sign coloring obstruction and two finite patches."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def load(name, file):
    spec = spec_from_file_location(name, file)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


geo = load('pentagrid', HERE/'geometry.py')
prev = load('cap81', HERE.parent/'math031/audit.py')
X = (50, 146, 230, 294, 336, 350)
Y = (49, 145, 229, 295, 337, 351)


def mean(n, f):
    return sum(comb(n, k)*f(n-2*k) for k in range(n+1)) / Q(2**n)


def basis(x, nodes, s):
    return Q(s, x)*prod(Q(s*s-y*y, x*x-y*y) for y in nodes if y != x)


def weights(n, nodes):
    return [mean(n, lambda s: s*basis(x, nodes, s)) for x in nodes]


def check_signal():
    prev.needed()
    target = 441*prev.wave.a.A
    w = weights(350, X)
    for j in range(1, 12, 2):
        assert sum(c*x**j for c, x in zip(w, X)) == mean(350, lambda s: s**(j+1))
    gain = abs(4096*sum(c*prev.layers.char(350, x, 13) for x, c in zip(X, w))
               /comb(350, 13))
    assert gain < 3
    cap = sum(map(abs, w)) + gain*Q(8, 10**8)
    assert cap < Q(926171, 100000) and target-cap > Q(7519, 10**6)

    def p(s):
        return sum((-1)**i*basis(x, Y, s) for i, x in enumerate(Y))
    assert max(abs(p(s)) for s in range(-351, 352, 2)) == 1
    high = mean(351, lambda s: s*p(s))
    assert high > target
    return cap, high


def check_patch(v, colors, r, expected, center, count):
    assert len(v) == len(set(v)) == len(colors) == 441
    assert set(colors) == set(range(expected))
    pairs = [(i,j) for i,j in combinations(range(441), 2) if colors[i] == colors[j]]
    assert len({k for pair in pairs for k in pair}) == 2*len(pairs)
    assert len(pairs) == 441-expected
    assert min(geo.distance(v[i],v[j]) for i,j in pairs) > r
    ball = [i for i in range(441) if geo.distance(v[i], v[center]) <= (r+1)//2]
    assert len(ball) == count and count > 350
    return pairs, ball


def cases():
    v, tiles = geo.patch()
    assert len(tiles) == 384
    for name, points, r, c, i, b in [('penrose',v,23,348,1,372),
                                     ('square',geo.square(),27,343,220,357)]:
        colors = json.loads((HERE/(name+'.json')).read_text())
        yield name, points, colors, r, c, i, b


def run():
    cap, high = check_signal()
    print(f'350-color cap {float(cap):.12f}, 351-color scalar control {float(high):.12f}')
    for name, *args in cases():
        pairs, ball = check_patch(*args)
        print(name, 'pairs', len(pairs), 'forced long edges', len(pairs)-90, 'clique', len(ball))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()

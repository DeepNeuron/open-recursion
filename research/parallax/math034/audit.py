"""Exact replay. Only the Python standard library and prior wave arithmetic."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from math import comb, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sun = load('sun', ROOT/'sun.py')
prior = load('signal', ROOT.parent/'math031/audit.py')
# m -> quadrature nodes, lower gap in millionths, within-group width
CASES = {
    44: ((15, 17, 53, 73, 85, 89), 3413420, 44),
    40: ((17, 19, 77, 101, 115, 121), 2555070, 8),
    20: ((39, 117, 183, 237, 269, 281), 385920, 1),
    12: ((49, 143, 225, 291, 331, 345), 30750, 1),
    11: ((51, 147, 231, 297, 339, 353), 0, 1),
}


NODES350 = (50, 146, 230, 294, 336, 350)


def count_edges(m, width):
    # Minimum total conflict edges by dynamic programming over 2*m classes.
    cost = {0: 0}
    for _ in range(2*m):
        nxt = {}
        for used, value in cost.items():
            for extra in range(5):
                nxt[used+extra] = min(nxt.get(used+extra, 10000), value+comb(extra+1, 2))
        cost = nxt
    return width*min(c for k, c in cost.items() if 441-8*m+k >= 351)


def mean(n, f):
    return sum(comb(n, k)*f(n-2*k) for k in range(n+1))/Q(2**n)


def basis(nodes, x, s):
    return Q(s, x)*prod(Q(s*s-y*y, x*x-y*y) for y in nodes if y != x)


def weights(n, nodes):
    return [mean(n, lambda s: s*basis(nodes, x, s)) for x in nodes]


def interpolation():
    nodes = [Q(i, 24) for i in range(4)]
    w = [prod((1-y)/(x-y) for y in nodes if x != y) for x in nodes]
    for j in range(4):
        assert sum(v*x**j for v, x in zip(w, nodes)) == 1
    assert sum(abs(v)*((1+x)/2)**39 for v, x in zip(w, nodes)) < Q(66, 10**8)
    return w


def collision(m):
    # k distinct labels from one group, t odd-multiplicity labels outside
    # those k draws (condition on the rest, including other groups).
    for k in range(2, 14):
        for t in range(14-k):
            ways = (t if k+1 == t else m-t if t+1 == k else 0)
            if k <= m and t <= m:
                assert m*ways <= 3*comb(m, k)
    assert max(3*m-2, 6) <= 3*m


def verify(n, nodes):
    assert all(0 < x <= n and x%2 == n%2 for x in nodes)
    w = weights(n, nodes)
    for j in range(1, 12, 2):
        assert sum(c*x**j for x, c in zip(nodes, w)) == mean(n, lambda s: s**(j+1))
    gain = abs(4096*sum(c*prior.layers.char(n, x, 13) for x, c in zip(nodes, w))
               /comb(n, 13))
    assert gain < 3
    return w, sum(map(abs, w))+3*Q(66, 10**8)


def run():
    prior.needed()
    b = 441*prior.wave.a.A
    assert Q(9269229, 10**6) < b < Q(9270, 1000)
    interpolation()
    assert verify(350, NODES350)[1] < Q(9269229, 10**6)
    pts = sun.patch()
    for case in sun.layouts(pts):
        sun.check(pts, *case)
    for m, (nodes, gap, width) in CASES.items():
        n = 441-8*m
        w, cap = verify(n, nodes)
        if gap:
            assert cap+Q(gap, 10**6) < Q(9269229, 10**6)
            if width > 1:
                collision(width)
            mass = Q(gap, 10**6)*max(1, Q(width, 3))
            edges = count_edges(m, width)
            assert edges == {44: 22968, 40: 3600, 20: 100, 12: 6}[m]
            print(f'm={m}, n={n}, cap {float(cap):.10f}, mass > {float(mass):.8f}, edges >= {edges}')
        else:
            def p(s):
                return sum((1 if c > 0 else -1)*basis(nodes, x, s)
                           for x, c in zip(nodes, w))
            assert max(abs(p(s)) for s in range(-n, n+1, 2)) == 1
            high = mean(n, lambda s: s*p(s))
            assert high > b
            print(f'm={m}, n={n}, scalar control {float(high):.10f}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()

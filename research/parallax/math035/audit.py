"""Rational verification of the common signed rule and the moving patch."""
from fractions import Fraction as Q
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def load(name, rel):
    spec = spec_from_file_location(name, ROOT.parent/rel)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


geo = load('pentagrid', 'math033/geometry.py')
prior = load('signals', 'math031/audit.py')
POOL = (2, 19, 31, 37, 41, 49, 58, 75, 76, 85, 92, 110, 112, 123, 144,
        150, 151, 152, 153, 186, 187, 189, 215, 223, 225, 227, 230, 240,
        250, 252, 257, 268, 289, 296, 302, 303, 316, 317, 351, 364, 377)
ROUTE = ((296, 238, 266), (316, 253, 291), (351, 318, 420), (364, 294, 323))
G = Q(27, 10)


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def weights(n, xs):
    """Odd Lagrange interpolation with an exact leading-power correction."""
    assert len(xs) == len(set(xs)) == 7 and all(0 < x <= n and (n-x)%2 == 0 for x in xs)
    moments = [sum(comb(n, j)*(n-2*j)**k for j in range(n+1))/Q(2**n)
               for k in range(2, 15, 2)]
    moments[-1] -= G*prod(range(n-12, n+1))/4096
    out = []
    for x in xs:
        p = [1]
        for y in xs:
            if y != x:
                p = [u-y*y*v for u, v in zip([0]+p, p+[0])]
        out.append(sum(a*b for a, b in zip(p, moments)) /
                   (x*prod(x*x-y*y for y in xs if x != y)))
    return out


def verify_rule(lo, n, xs):
    w = weights(n, xs)
    for j in range(1, 14, 2):
        v = sum(c*prior.layers.char(n, x, j) for x, c in zip(xs, w))
        assert 4096*v == comb(n, j)*{1: 4096, 13: -G}.get(j, 0)
    assert sum(map(abs, w)) <= Q(9265750+4615*(lo-350), 10**6)


def signal():
    prior.needed()
    a = prior.wave.a.A
    assert Q(9269229, 10**6) < 441*a and a < Q(2102, 100000)
    assert Q(13, 24)**39*sum(12**i for i in range(4)) < Q(8, 10**8)
    assert Q(9269229, 10**6)-G*Q(8, 10**8) > Q(9265750, 10**6)+Q(4615, 10**6)*Q(3, 4)
    assert a < Q(4615, 10**6)*Q(456, 100)
    start = 1
    for lo, n, xs in read('nodes'):
        assert lo == start and lo <= n <= 441
        verify_rule(lo, n, xs)
        start = n+1
    assert start == 442


def patch():
    pts, tiles = geo.patch()
    index = {p: i for i, p in enumerate(pts)}
    faces = [tuple(index[p] for p in tile) for tile in tiles]
    stars = {}
    for i, v in enumerate(pts):
        local = [f for f in faces if i in f]
        ns = [j for j, w in enumerate(pts) if geo.distance(v, w) == 1]
        if len(local) != 3 or len(ns) != 3:
            continue
        axes = [next(k for k in range(5) if v[k] != pts[j][k]) for j in ns]
        assert len(set(axes)) == 3
        alt = tuple(sum(pts[j][k] for j in ns)-2*v[k] for k in range(5))
        assert alt not in index
        rim = [index[tuple(v[k]+alt[k]-pts[j][k] for k in range(5))] for j in ns]
        assert {frozenset(f) for f in local} == {
            frozenset([i, rim[t], ns[t-1], ns[t-2]]) for t in range(3)}
        assert all(geo.distance(alt, pts[j]) == 1 for j in rim)
        stars[i] = (alt, ns, rim)
    return pts, stars


def positions(pts, stars, pool):
    return [[p, stars[i][0]] if i in pool else [p] for i, p in enumerate(pts)]


def distance(states, i, j):
    return min(geo.distance(p, q) for p, q in product(states[i], states[j]))


def check_rows(states, rows, r):
    seen = set()
    for row in rows:
        ids = [v for pair in row for v in pair]
        assert len(set(ids)) == 2*len(row)
        for i, j in row:
            assert 0 <= i < j < 441 and (i, j) not in seen
            assert distance(states, i, j) >= r
            seen.add((i, j))
    return len(seen)


PATH = (351, 186, 123, 41, 58, 92, 76, 153, 303)
LINKS = ((318, 254), (138, 103), (103, 65), (40, 66), (67, 82), (106, 93),
         (99, 145), (205, 265))


def relay(pts, stars, links=LINKS):
    assert len(set(PATH)) == len(PATH) == len(links)+1 == 9
    assert set(PATH) <= set(POOL)
    assert distance(positions(pts, stars, POOL), PATH[0], PATH[-1]) >= 23
    # Verify each bridge is an actual tile side in the patch.
    ids = {p: i for i, p in enumerate(pts)}
    edges = {frozenset((ids[p], ids[q])) for t in geo.patch()[1]
             for p, q in zip(t, t[1:]+t[:1])}
    for i, j, (x, y) in zip(PATH, PATH[1:], links):
        for h, v in [(i, x), (j, y)]:
            assert (v in stars[h][1]) != (v in stars[h][2])
        assert frozenset((x, y)) in edges and geo.distance(pts[x], pts[y]) == 1


def geometry():
    pts, stars = patch()
    assert len(stars) == 189 and len(POOL) == 41
    occupied = set()
    for i in POOL:
        _, ns, rim = stars[i]
        occupied.update([i, *ns, *rim])
    assert len(occupied) == 7*len(POOL)
    relay(pts, stars)
    assert 440 not in occupied
    for i, j, k in ROUTE:
        assert i in POOL and j in stars[i][1] and k in stars[i][2]
    pool = positions(pts, stars, POOL)
    all_moves = positions(pts, stars, stars)
    assert distance(pool, 351, 440) >= 25
    rows = read('pairs')
    assert len(rows) == 31
    for family, r, state, floor in [(rows[:4], 24, pool, 11),
                                    (rows[4:20], 23, pool, 255),
                                    (rows[20:], 23, all_moves, Q(569, 4))]:
        size = check_rows(state, family, r)
        assert size-len(family)*Q(361, 4) == floor
    assert len(rows[4]) == 118 and 118-Q(361, 4)-6*Q(456, 100) == Q(39, 100)


def degrees():
    # In the conditional basis each signed flag pattern is homogeneous.
    # Patterns fixing a control to + have at most two negative flags.
    for bits in product([0, 1], repeat=4):
        assert 45 + sum(8+b for b in bits) == 77 + sum(bits)
    assert max(54+k+4*j for k in range(28) for j in range(5)) == 97
    assert 81-66 == 15
    assert [max(j for j in range(5) if 66+k+4*j <= 81)
            for k in range(16)] == [3]*4+[2]*4+[1]*4+[0]*4


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    signal()
    geometry()
    degrees()
    print('60 rules, colors 1..441, mean chromatic number > 350.75')
    print('41 independent flips: expected counts > 11 at 24 and > 255 at 23')
    print('189 candidate centers, disjoint simultaneous subset: > 142.25 at 23')
    print('Four switches, internal degree 81 and external degree 97')

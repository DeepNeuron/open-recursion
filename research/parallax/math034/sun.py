"""Five Robinson subdivisions. Coordinates in Z[phi] + exp(i*pi/5) Z[phi]."""
from functools import cmp_to_key
from math import isqrt

# A point (a,b,c,d) is a+b*phi + (c+d*phi)*exp(i*pi/5).
ZERO = (0, 0, 0, 0)


def add(u, v):
    return tuple(x+y for x, y in zip(u, v, strict=True))


def sub(u, v):
    return tuple(x-y for x, y in zip(u, v, strict=True))


def phi(u):
    a, b = u
    return b, a+b


def mul(u, v):
    (a, b), (c, d) = u, v
    return a*c+b*d, a*d+b*c+b*d


def norm(u):
    x, y = u[:2], u[2:]
    return add(add(mul(x, x), mul(y, y)), phi(mul(x, y)))


def rotate(u):
    x, y = u[:2], u[2:]
    return sub(sub((0, 0), x), phi(y)) + phi(add(x, y))


def sign(u):
    a, b = u
    if not b:
        return (a > 0)-(a < 0)
    # A nonzero irrational cannot tie an integer.
    t = isqrt(5*b*b)
    return 1 if 2*a+b+(t if b > 0 else -1-t) >= 0 else -1


def split(a, b):
    x, y, z, w = sub(b, a)
    return add(a, (y-x, x, w-z, z))


def children(t):
    obtuse, a, b, c = t
    if not obtuse:
        p = split(a, b)
        return [(False, c, p, b), (True, p, c, a)]
    q, r = split(b, a), split(b, c)
    return [(True, r, c, a), (True, q, r, b), (False, r, q, a)]


def patch():
    # Outer radius phi^5. Centroids are stored tripled.
    tiles = {'': (False, ZERO, (3, 5, 0, 0), (0, 0, 3, 5))}
    for count in (2, 5, 13, 34, 89):
        tiles = {s+str(i): u for s, t in tiles.items() for i, u in enumerate(children(t))}
        assert len(tiles) == count
    pts = {s: add(a, add(b, c)) for s, (_, a, b, c) in tiles.items()}

    def cmp(i, j):
        return sign(sub(norm(pts[i]), norm(pts[j]))) or (i > j)-(i < j)

    keys = sorted(pts, key=cmp_to_key(cmp))
    assert len(set(pts.values())) == 89
    return [(s, pts[s]) for s in keys[:44]]


# Each row is one bundle of eight positions, using zero-based radial ranks.
BANDS = ((21, 22, 28, 38, 41, 31, 35, 42),
         (13, 14, 15, 10, 11, 12, 7, 8),
         (19, 23, 27, 17, 20, 25, 33, 39),
         (36, 37, 43, 24, 29, 32, 34, 40),
         (4, 6, 9, 16, 18, 26, 30, 5))


def layouts(points):
    order = sorted(range(24, 44), key=lambda i: points[i][0])
    return [
        # active ranks per sector, cyclic bundles, separation in hundredths,
        # required prefix difference (zero means exact alignment)
        (40, BANDS, 443, 4),
        (20, [order[j::4] for j in range(4)], 631, 4),
        (12, [[j]*5 for j in range(32, 44)], 759, 0),
    ]


def edges(m, groups):
    """Pairs (base index, other index, rotation in fifth-turns)."""
    if m == 40:
        for i, g in enumerate(groups):
            for r in (1, 2):
                for x in g:
                    for y in groups[(i+r) % 5]:
                        yield x, y, r
    else:
        for g in groups:
            for i in range(5):
                for r in (1, 2):
                    yield g[i], g[(i+r) % 5], r


def check(points, m, groups, bound, prefix):
    if m == 40:
        assert len(groups) == 5 and all(len(g) == 8 for g in groups)
        assert sorted(sum(map(list, groups), [])) == list(range(4, 44))
    else:
        assert all(len(g) == 5 for g in groups)
        if m == 20:
            assert sorted(sum(groups, [])) == list(range(24, 44))
        else:
            assert groups == [[j]*5 for j in range(32, 44)]
    for i, j, r in edges(m, groups):
        a, x = points[i]
        b, y = points[j]
        assert (a[:prefix] != b[:prefix]) if prefix else (i == j)
        for _ in range(r):
            y = rotate(y)
        u, v = norm(sub(x, y))
        assert sign((10000*u-9*bound**2, 10000*v)) > 0

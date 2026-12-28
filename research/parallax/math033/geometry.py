"""Integer coordinates for a regular pentagrid with shifts summing to zero."""
from functools import cmp_to_key
from itertools import combinations, product
from math import isqrt

SHIFT = (1, 2, 4, 8, -15)
DEN = 37
# sin(k * 72 degrees) / sin(36 degrees) in the basis (1, phi)
SINE = ((0, 0), (0, 1), (1, 0), (-1, 0), (0, -1))


def floor_phi(a, b, den=1):
    """Floor of (a + b*phi)/den. sqrt(5)*b is irrational unless b = 0."""
    t = isqrt(5*b*b)
    return (2*a+b+(t if b >= 0 else -t-1))//(2*den)


def ratio(k, j):
    a, b = SINE[k % 5]
    u, v = SINE[j % 5]
    assert u or v
    if u:
        return a*u, b*u
    # 1/phi = phi-1
    return (b-a)*v, a*v


def corners(i, j, x, y):
    """The four cell labels around a two-line crossing."""
    base = [0]*5
    for k in range(5):
        if k in (i, j):
            continue
        a, b = ratio(j-k, j-i)
        c, d = ratio(k-i, j-i)
        u, v = DEN*x-SHIFT[i], DEN*y-SHIFT[j]
        m, n = a*u+c*v+SHIFT[k], b*u+d*v
        assert n or m % DEN
        base[k] = -floor_phi(-m, -n, DEN)
    for h, t in ((0, 0), (1, 0), (1, 1), (0, 1)):
        base[i], base[j] = x+h, y+t
        yield tuple(base)


def radius(v):
    a, b, c = [sum(v[i]*v[(i+j) % 5] for i in range(5)) for j in range(3)]
    return a-b, b-c


def compare(x, y):
    a, b = radius(x)
    c, d = radius(y)
    if (a, b) == (c, d):
        return (x > y)-(x < y)
    return -1 if floor_phi(a-c, b-d) < 0 else 1


def patch():
    tiles = [list(corners(i, j, x, y)) for i, j in combinations(range(5), 2)
             for x, y in product(range(-8, 9), repeat=2)]
    vertices = {v for tile in tiles for v in tile}
    chosen = sorted(vertices, key=cmp_to_key(compare))[:441]
    keep = set(chosen)
    return chosen, [t for t in tiles if keep.issuperset(t)]


def square():
    return list(product(range(21), repeat=2))


def distance(x, y):
    return sum(abs(a-b) for a, b in zip(x, y, strict=True))

"""Learn functions of ordered readings from view pairs. No orbit labels here."""
from fractions import Fraction
from math import gcd, lcm


def features(row):
    a, b, c = row
    return (a, b, c, a*a, b*b, c*c, a*b, a*c, b*c)


def nullspace(rows, width):
    """Return rank and canonical primitive integer generators over Q."""
    r = [[Fraction(x) for x in row] for row in rows]
    pivots = []
    for col in range(width):
        i = len(pivots)
        j = next((j for j in range(i, len(r)) if r[j][col]), None)
        if j is None:
            continue
        r[i], r[j] = r[j], r[i]
        r[i] = [x / r[i][col] for x in r[i]]
        for j, row in enumerate(r):
            if j != i and row[col]:
                r[j] = [x - row[col]*y for x, y in zip(row, r[i], strict=True)]
        pivots.append(col)

    out = []
    for free in range(width):
        if free in pivots:
            continue
        v = [Fraction(0)] * width
        v[free] = Fraction(1)
        for i, col in enumerate(pivots):
            v[col] = -r[i][free]
        scale = lcm(*(q.denominator for q in v))
        z = [int(q*scale) for q in v]
        divisor = gcd(*z) * (1 if next(x for x in z if x) > 0 else -1)
        out.append(tuple(x // divisor for x in z))
    return len(pivots), tuple(out)


def discover(pairs, *, compressed=False, linear=False):
    width = 3 if linear else 9
    rows = [tuple(x-y for x, y in zip(features(a), features(b)))[:width]
            for a, b in pairs]
    if compressed:
        if linear:
            raise ValueError("compression needs quadratic features")
        rows.append((0, 0, 0, 1, 1, 1, 0, 0, 0))
    return nullspace(rows, width)


def encode(basis, row):
    return tuple(sum(x*y for x, y in zip(v, features(row))) for v in basis)

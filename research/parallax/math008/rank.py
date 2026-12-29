"""Exact rank obstruction for a supplied family of perturbation masks.

Small cubes only. Values in the input table are ordered by binary vertex.
A failed necessary test is not a proof that the input satisfies (1).
"""
from fractions import Fraction as F


def character(x, mask):
    return (-1)**((x & mask).bit_count())


def eliminate(rows, width):
    """Return nullity and one null direction by rational row reduction."""
    a = [list(map(F, row)) for row in rows]
    pivots = []
    for col in range(width):
        k = len(pivots)
        pivot = next((j for j in range(k, len(a)) if a[j][col]), None)
        if pivot is None:
            continue
        a[k], a[pivot] = a[pivot], a[k]
        a[k] = [v/a[k][col] for v in a[k]]
        for j, row in enumerate(a):
            if j != k and row[col]:
                a[j] = [v-row[col]*u for v, u in zip(row, a[k])]
        pivots.append(col)
    free = [j for j in range(width) if j not in pivots]
    if not free:
        return 0, None
    v = [F(0)]*width
    v[free[0]] = F(1)
    for row, col in zip(a, pivots):
        v[col] = -row[free[0]]
    return len(free), v


def box_vertex(rows, width):
    """Move in the null space while keeping every saturated entry fixed."""
    a = [F(0)]*width
    rows = list(rows)
    k, v = eliminate(rows, width)
    while v is not None:
        t = min((F(1 if y > 0 else -1)-x)/y for x, y in zip(a, v) if y)
        a = [x+t*y for x, y in zip(a, v)]
        for j, y in enumerate(v):
            if y and abs(a[j]) == 1:
                rows.append([int(i == j) for i in range(width)])
        _, v = eliminate(rows, width)
    return k, a


def screen(table, masks, degree):
    """Return (4) and a signed perturbation. The input degree is checked."""
    f, masks = list(map(F, table)), tuple(masks)
    N = len(f)
    if N < 2 or N & (N-1) or max(map(abs, f)) > 1:
        raise ValueError("expected a bounded nonempty cube of positive dimension")
    if (not masks or len(set(masks)) != len(masks)
            or any(not 0 < s < N or s.bit_count() > degree for s in masks)):
        raise ValueError("invalid perturbation masks")
    bits = [1 << i for i in range(N.bit_length()-1)]
    coeff = [sum(y*character(x, s) for x, y in enumerate(f))/N for s in range(N)]
    if any(y and s.bit_count() > degree for s, y in enumerate(coeff)):
        raise ValueError("degree cap exceeded")
    V = sum(y*y for y in coeff[1:])
    if not V:
        raise ValueError("constant input")
    I = [sum(y*y for s, y in enumerate(coeff) if b & s) for b in bits]
    M = max(I)
    rows = [[character(x, s) for s in masks] for x, y in enumerate(f) if abs(y) == 1]
    rows += [[coeff[s] if b & s else 0 for s in masks]
             for b, value in zip(bits, I) if value == M]
    k, a = box_vertex(rows, len(masks))
    overlap = max(sum(bool(b & s) for s in masks) for b in bits)
    # Pick the sign with nonnegative covariance, even without stationarity.
    if sum(y*coeff[s] for y, s in zip(a, masks)) < 0:
        a = [-y for y in a]
    h = [sum(y*character(x, s) for y, s in zip(a, masks)) for x in range(N)]
    return dict(nullity=k, overlap=overlap, rejected=2*M*k >= V*overlap,
                direction=h, weights=a)

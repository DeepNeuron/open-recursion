"""PRE-3525. Verify rational certificates rather than trust a search solver."""
from fractions import Fraction as Q
from functools import cache
from math import comb
import json

N = 441
GRID = range(1, N+1, 2)
W = {x: Q(comb(N, (N-x)//2), 2**(N-1)) for x in GRID}
# Signed positive contacts. Negative x means saturation at -1 on layer |x|.
CONTACTS = {
    11: (441, 303, -389, -193, 65),
    13: (425, -441, -191, -375, 295, 65),
    15: (441, -345, -431, -179, 397, 65, 271),
    17: (433, -441, 249, 369, -409, -167, -315, 63),
    19: (-435, 441, -385, 343, 415, 63, 227, -153, -289),
    21: (-421, 435, -441, 395, -267, 61, -361, 59, 207, 317),
}


def wave(d, u):
    a, b = -u, u
    for _ in range(d//2):
        a, b = b, 2*(1-2*u*u)*b-a
    return b


def first(p):
    return sum(W[x]*x*p[x] for x in GRID)/N


BASE = {x: wave(21, Q(x, 2*N)) for x in GRID}
A = first(BASE)
POWER = N*A*A


@cache
def kraw(x, j):
    """Sum of all order-j Walsh characters on the layer with sign sum x."""
    if j == 0:
        return 1
    if j == 1:
        return x
    value = x*kraw(x, j-1) - (N-j+2)*kraw(x, j-2)
    assert value % j == 0
    return value//j


def solve(matrix, rhs):
    """Exact elimination. Certificates use nonsingular Gram matrices."""
    rows = [[*r, b] for r, b in zip(matrix, rhs, strict=True)]
    for i in range(len(rows)):
        v = rows[i][i]
        assert v
        rows[i] = [Q(z, v) for z in rows[i]]
        for j, row in enumerate(rows):
            if j != i:
                rows[j] = [a-row[i]*b for a, b in zip(row, rows[i], strict=True)]
    return [r[-1] for r in rows]


def optimum(d, contacts):
    levels = range(3, d+1, 2)

    def gram(x, y):
        return sum(Q(kraw(x, j)*kraw(y, j), comb(N, j)) for j in levels)

    lam = solve([[gram(x, y) for y in contacts] for x in contacts],
                [A*x-1 for x in contacts])
    assert min(lam) > 0
    c = {j: -sum(z*kraw(x, j) for z, x in zip(lam, contacts))/comb(N, j)
         for j in levels}
    assert c[d] and all(comb(N, j)*c[j]+sum(z*kraw(x, j)
                        for z, x in zip(lam, contacts)) == 0 for j in levels)

    def p(x):
        return A*x+sum(c[j]*kraw(x, j) for j in levels)

    assert all(p(x) == 1 for x in contacts)
    table = {x: p(x) for x in GRID}
    assert max(map(abs, table.values())) == 1 and first(table) == A
    assert sum(W[x]*(table[x]-A*x)**2 for x in GRID) == sum(
        comb(N, j)*v*v for j, v in c.items())
    return table


def corrected_clip():
    """Solve E[S clip(b S)] = N A by identifying the linear layers."""
    for t in GRID:
        b = (N*A-sum(W[x]*x for x in GRID if x > t))/sum(
            W[x]*x*x for x in GRID if x <= t)
        if b*t <= 1 < b*(t+2):
            return {x: min(b*x, Q(1)) for x in GRID}, b
    raise AssertionError('No consistent saturation threshold')


def metrics(p, d, matched=True):
    def signed(x):
        return p[x] if x > 0 else -p[-x]

    # A degree upper bound is supplied by construction. Check the top level.
    assert sum(W[x]*p[x]*kraw(x, d) for x in GRID)
    peak = max(map(abs, p.values()))
    assert peak <= 1
    a = first(p)
    assert (a == A) == matched
    v = sum(W[x]*p[x]**2 for x in GRID)
    m = sum(comb(N-1, i)*(signed(N-2*i)-signed(N-2*i-2))**2
            for i in range(N))/2**(N+2)
    return dict(degree=9*d, peak=peak, aligned=N*a, variance=v, tail=v-N*a*a,
                tail_share=(v-N*a*a)/v, max_influence=m, ratio=(9*d)**2*m/v**2,
                projection_match=matched)


def rare():
    bad = [x for x in GRID if A*x > 1]
    loss = sum(W[x]*x*(A*x-1) for x in bad)
    safe = [x for x in GRID if A*x <= 1]
    gain = max(x*(1-A*x) for x in safe)
    x = max(safe, key=lambda y: y*(1-A*y))
    extra = loss/gain
    assert 0 < extra < W[x]
    bad_mass = sum(W[x] for x in bad)
    return dict(first_unsafe=min(bad), violation_mass=bad_mass,
                lost_aligned=loss, best_safe_layer=x, extra_mass=extra,
                support_infimum=bad_mass+extra,
                odd_degree_11_support_floor=sum(W[y] for y in GRID if y >= 11))


def run():
    assert sum(W.values()) == 1 and 9 < N*A < 11
    assert 69 < Q(15, 2)*N*A < 70
    baseline = metrics(BASE, 21)
    raw = metrics({x: min(A*x, Q(1)) for x in GRID}, N, False)
    clipped, b = corrected_clip()
    floor = metrics(clipped, N)
    support = rare()
    assert baseline['aligned']-raw['aligned'] == support['lost_aligned']
    rows = []
    for d, contacts in CONTACTS.items():
        cheb = {x: wave(d, Q(x, N)) for x in GRID}
        scale = A/first(cheb)
        assert 0 < scale <= 1
        reference = metrics({x: scale*y for x, y in cheb.items()}, d)
        best = metrics(optimum(d, contacts), d)
        assert floor['tail'] <= best['tail'] <= reference['tail']
        rows.append(dict(logical_degree=d, chebyshev=reference, minimum=best,
                         tail_improves=best['tail'] < baseline['tail'],
                         ratio_improves=best['ratio'] < baseline['ratio']))
    return dict(original=baseline, raw_clip=raw, calibrated_clip=floor,
                calibrated_slope=b, support=support, candidates=rows)


def display(value):
    """Render fractions rounded to nearest 10^-12, ties to even."""
    return format(round(value, 12), '.12f')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), default=display, indent=2))

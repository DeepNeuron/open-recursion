"""Exact constants for the MATH-026B lower bound. Standard library only."""
from fractions import Fraction as Q
from math import comb, prod

N = 441
NODES = (65, 193, 303, 389, 441)
FALL = prod(range(N-10, N+1))


def mean(f):
    """Expectation of an even function on the 441-sign cube."""
    return Q(sum(comb(N, j)*f(N-2*j) for j in range(N//2+1)), 2**(N-1))


def wave_num(x):
    return sum((-1)**j*comb(21, 2*j+1)*x**(2*j+1)
               *((2*N)**2-x*x)**(10-j) for j in range(11))


def quadrature(nodes=NODES):
    """Odd interpolation at five nodes, with a signed order-11 residual."""
    weights = []
    for x in nodes:
        rest = [y for y in nodes if y != x]
        weights.append(mean(lambda s: s*s*prod(s*s-y*y for y in rest))
                       / (x*prod(x*x-y*y for y in rest)))
    for j in range(1, 10, 2):
        assert sum(w*x**j for w, x in zip(weights, nodes)) == mean(lambda s: s**(j+1))
    r = mean(lambda s: s**12)-sum(w*x**11 for w, x in zip(weights, nodes))
    return weights, r


def lower():
    b = mean(lambda s: s*wave_num(s))/(2*N)**21
    weights, residual = quadrature()
    return (b-sum(map(abs, weights)))*FALL/(1024*abs(residual))


def extrapolation():
    """Each row is a linear combination of samples at w=1/3,3/7,1/2.
    Cancel powers of w before applying the degree bound on the smaller disk.
    """
    radii = (Q(1, 2), Q(2, 5), Q(1, 3))
    flags = tuple((1-t)/(1+t) for t in radii)
    rows = ((1, 0, 0), (Q(7, 2), Q(-7, 2), 0), (9, -21, 12))
    for j in range(3):
        assert sum(c*w**j for row in rows for c, w in zip(row, flags)) == (j == 0)
    bounds = []
    for m, row in enumerate(rows):
        for j in range(m):
            assert sum(c*w**j for c, w in zip(row, flags)) == 0
        cost = sum(abs(c)*((1+t)/2)**33 for c, t in zip(row, radii))
        bounds.append(cost / radii[m]**(11-4*m))
    return bounds


def run():
    need = lower()
    terms = extrapolation()
    two_channels = Q(11, 16)**11 / Q(3, 8)**3
    assert need > Q(1, 2)
    assert sum(terms) < Q(3, 8) and two_channels < Q(3, 8)
    for name, x in [('required', need), ('physical cap 77', sum(terms)),
                    ('majority cap 83 and first-tree cap 91', two_channels)]:
        print(f'{name}: {float(x):.12f}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()

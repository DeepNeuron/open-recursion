"""Exploratory exact odd-wave check. Work in logical Hamming layers."""
from fractions import Fraction as Q
from math import comb


def sine(h, x):
    # sin((k+2)a) = 2 cos(2a) sin(ka) - sin((k-2)a), x = sin(a)
    old, new = -x, x
    for _ in range(h//2):
        old, new = new, 2*(1-2*x*x)*new-old
    return new


def layers(h):
    if h <= 0 or h % 2 == 0:
        raise ValueError("use a positive odd frequency")
    n = h*h
    var = cov = error = influence = Q(0)
    for i in range(n+1):
        x = Q(n-2*i, 2*n)
        f = sine(h, x)
        assert -1 <= f <= 1
        p = Q(comb(n, i), 2**n)
        var += p*f*f
        cov += p*f*(h*x)
        error += p*(f-h*x)**2
        if i:
            influence += Q(comb(n-1, i-1), 2**(n-1))*(f-previous)**2/4
        previous = f
    # E[(hx)^2] = 1/4. Symmetry makes the first projection proportional to hx.
    return var, 4*cov*cov/var, error, influence/2


if __name__ == '__main__':
    for h in (1, 3, 5, 7, 9, 15, 21):
        print(h, *(f'{float(v):.8f}' for v in layers(h)))

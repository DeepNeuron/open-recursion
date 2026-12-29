"""Exact spectral evaluator. No edge differences or interpolation here."""
from functools import cache
from math import comb


def walsh(values):
    a = list(values)
    stride = 1
    while stride < len(a):
        for start in range(0, len(a), 2 * stride):
            for i in range(start, start + stride):
                a[i], a[i+stride] = a[i]+a[i+stride], a[i]-a[i+stride]
        stride *= 2
    return a


@cache
def column(n, k):
    # Sum of a fixed k-bit character over each Hamming sphere.
    return tuple(sum((-1)**j * comb(k, j) * comb(n-k, w-j)
                     for j in range(max(0, w+k-n), min(k, w)+1))
                 for w in range(n+1))


def spectrum(n, values, symmetric):
    """Return degree and variance/influences in units of (2**n * denominator)^-2."""
    if symmetric:
        levels = [sum(v*c for v, c in zip(values, column(n, k)))**2
                  for k in range(1, n+1)]
        v = sum(comb(n, k)*a for k, a in enumerate(levels, 1))
        i = sum(comb(n-1, k-1)*a for k, a in enumerate(levels, 1))
        return max((k for k, a in enumerate(levels, 1) if a), default=0), v, (i,)*n
    a = walsh(values)
    a[0] = 0
    d = max((s.bit_count() for s, t in enumerate(a) if t), default=0)
    return d, sum(t*t for t in a), tuple(
        sum(t*t for s, t in enumerate(a) if s >> j & 1) for j in range(n))

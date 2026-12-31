"""Synthetic response generator, inverse problem and held-out checks."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import factorial, isqrt
import json
import sys

DOMAIN = range(1, 7)
WORLDS = tuple((a, b, u, v) for a, b, u, v in product(DOMAIN, repeat=4) if a != b)
SCALE = 60
DELAY = 3


def observations(world, offset=0):
    """Read the 2 x 2 table, including arbitrary additive polynomials.

    The instrument returns factorial coefficients multiplied by 60^k.
    The common scaling avoids roundoff. The decoder only gets the contrast.
    """
    a, b, u, v = world
    for k in range(DELAY + 6):
        n = k - DELAY
        row = [offset + k*k, 2*k - offset]
        col = [k + 3*offset, 1 - k*k]
        table = [[factorial(k)*(r+s) for s in col] for r in row]
        if n >= 0:
            table[0][0] += factorial(k)*u*a**n
            table[0][1] += factorial(k)*v*b**n
        yield table


def series(world, offset=0, swap=False):
    for k, table in enumerate(observations(world, offset)):
        if swap:
            table.reverse()
        ((p, q), (r, s)) = table
        delta = p+s-q-r
        m, rem = divmod(delta, factorial(k))
        if rem:
            raise ValueError("nonintegral normalized coefficient")
        yield m


def exact_div(n, d):
    if not d or n % d:
        raise ValueError("incompatible or degenerate moments")
    return n // d


def recover(data):
    """Solve the recurrence without consulting the finite candidate list."""
    m0, m1, m2, m3 = data
    det = m0*m2 - m1*m1
    total = exact_div(m0*m3 - m1*m2, det)
    prod = exact_div(m1*m3 - m2*m2, det)
    disc = total*total - 4*prod
    if disc <= 0 or isqrt(disc)**2 != disc:
        raise ValueError("expected two distinct integral rates")
    lo = exact_div(total-isqrt(disc), 2)
    hi = total-lo
    w_hi = exact_div(m1-lo*m0, hi-lo)
    w_lo = m0-w_hi
    if lo <= 0 or w_hi*w_lo >= 0:
        raise ValueError("expected positive rates and opposite signed weights")
    if w_hi > 0:
        return hi, lo, w_hi, -w_lo
    return lo, hi, w_lo, -w_hi


def jump(rate, weight, j):
    # Remove the common 2*pi*60 factor from the lateral discontinuity.
    return Fraction(weight, rate**4 * 2**(j * exact_div(SCALE, rate)))


def scores(world):
    a, b, u, v = world
    for j in (1, 2, 3):
        x, y = jump(a, u, j), jump(b, v, j)
        yield 2 if x == y else int((x < y) == (a < b))


def traces():
    return [tuple(series(w))[DELAY:] for w in WORLDS]


def panel(data, length):
    groups = defaultdict(list)
    for key, w in zip(data, WORLDS, strict=True):
        groups[key[:length]].append(w)
    certain = sum(len(g) for g in groups.values() if len({a < b for a, b, _, _ in g}) == 1)
    return dict(transcripts=len(groups), singleton=sum(len(g) == 1 for g in groups.values()),
                certain=certain, ambiguous=len(data)-certain)


def code(i, j, data):
    # Digit units encode common prefix length through four.
    # Five added iff the two limiting actions differ.
    length = next((k for k in range(4) if data[i][k] != data[j][k]), 4)
    a, b, _, _ = WORLDS[i]
    c, d, _, _ = WORLDS[j]
    return length + 5*((a < b) != (c < d))


def rows(data):
    for i, (w, m) in enumerate(zip(WORLDS, data, strict=True)):
        row = ''.join(str(code(i, j, data)) for j in range(i+1, len(data)))
        print(*w, *m, *scores(w), row or '-')


def summary(data):
    paired = 0
    held = 0
    renamed = 0
    for w, m in zip(WORLDS, data, strict=True):
        found = recover(m[:4])
        paired += found == w
        a, b, _, _ = found
        held += sum((a+b)*m[i-1]-a*b*m[i-2] == m[i] for i in (4, 5))
        swapped = tuple(series(w, offset=19, swap=True))[DELAY:]
        renamed += recover(swapped[:4]) == (w[1], w[0], w[3], w[2])
    outcomes = list(zip(*(scores(w) for w in WORLDS)))
    return dict(prefix=[panel(data, k) for k in range(5)],
                recovered=paired, held_out=held, swapped=renamed,
                coupling=[dict(same=g.count(1), reversed=g.count(0), ties=g.count(2))
                          for g in outcomes])


if __name__ == '__main__':
    data = traces()
    if sys.argv[1:] == ['rows']:
        rows(data)
    else:
        print(json.dumps(summary(data), indent=2, sort_keys=True))

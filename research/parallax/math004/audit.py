"""PRE-3104. Vertex-space checks with an independent coefficient evaluator."""
from fractions import Fraction as F
from itertools import product
import json

if __package__:
    from . import transport
else:
    import transport

X = range(8)
BITS = (1, 2, 4)
PAIRS = ((1, 2), (1, 4), (2, 4))
OPTIONS = [(0, 0, 0), *product((-1, 1), repeat=3)]


def character(s, x):
    return (-1)**((s & x).bit_count())


def direct(f, i, j, sign):
    def mean(x):
        return F(sum(f[y] for y in X if not (x ^ y) & (i | j)), 2) - F(sum(f), 8)

    values = [mean(x) for x in X]
    if sign == 0:
        return values
    out = []
    for x in X:
        # Exchange bits, complementing both for a twisted exchange.
        same = bool(x & i) == bool(x & j)
        y = x ^ i ^ j if same == (sign < 0) else x
        out.append((values[x]+values[y])/2)
    return out


def spectral(a, i, j, sign):
    b, c = a[i], a[j]
    if sign:
        b, c = (b+sign*c)/2, (c+sign*b)/2
    return [b*character(i, x)+c*character(j, x)+a[i | j]*character(i | j, x)
            for x in X]


def inner(f, g, bits=()):
    if not bits:
        return sum(f[x]*g[x] for x in X)*F(1, 8)
    return sum((f[x]-f[x ^ i])*(g[x]-g[x ^ i])
               for i in bits for x in X)*F(1, 32)


def check(f, opts, a, d, M):
    g = [direct(f, i, j, t) for (i, j), t in zip(PAIRS, opts)]
    if g != [spectral(a, i, j, t) for (i, j), t in zip(PAIRS, opts)]:
        raise ArithmeticError(('projection', f, opts))
    centered = [v-a[0] for v in f]
    h = [sum(vals)/2 for vals in zip(*g)]
    r = [x-y for x, y in zip(centered, h)]
    for bits in (BITS, ()):
        A = sum(inner(z, z, bits) for z in g)/2
        H = inner(h, h, bits)
        cross = inner(h, r, bits)
        if (cross != A-H or cross < 0 or
                inner(centered, centered, bits) != H+inner(r, r, bits)+2*cross):
            raise ArithmeticError(('balance', f, opts, bits, A, H, cross))
    # Last iteration used variance.
    K = 10*d*d
    peak = sum(max(map(abs, z)) for z in g)/2
    C = F(0)
    for z in g:
        v = inner(z, z)
        if v:
            q = sum(x**4 for x in z)/8
            C = max(C, 2*v**3/(inner(z, z, BITS)*q))
    if peak > K or A*A > M*K*K*C:
        raise ArithmeticError(('bounds', f, opts, peak, A, M, K, C))
    return dict(positive_variance_cross=cross,
                negative_first_cross=inner(h, r, (1,)),
                unit_overclaim=2*A-inner(centered, centered) if not opts[0] else 0)


def run():
    counts = dict(tables=0, cases=0, positive_variance_cross=0,
                  negative_first_cross=0, unit_overclaim=0)
    first = {}
    for f in product((-1, 1), repeat=8):
        counts['tables'] += 1
        a = [F(sum(f[x]*character(s, x) for x in X), 8) for s in X]
        d = max(s.bit_count() for s in X if a[s])
        M = max(inner(f, f, (i,)) for i in BITS)
        for opts in OPTIONS:
            counts['cases'] += 1
            for key, val in check(f, opts, a, d, M).items():
                if (val < 0 if key == 'negative_first_cross' else val > 0):
                    counts[key] += 1
                    first.setdefault(key, dict(table=list(f), signs=list(opts),
                                               value=str(val)))
    if not all(counts.values()):
        raise ArithmeticError(counts)
    return dict(counts=counts, witnesses=first, transport=transport.run())


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))

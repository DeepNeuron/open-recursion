"""Replay PRE-3421 with direct gates, conditional products and exact Walsh sums."""
from fractions import Fraction as Q
from itertools import product
import json
from math import ceil, cos, exp, fsum, isqrt, pi, prod, sin


def leaf(x, v, n):
    while v < n-1:
        v = 2*v + 1 + ((x >> v) & 1)
    return v


def apply(x, roots, n, word):
    for op in word:
        for v in roots:
            x ^= 1 << (v if op == 'A' else leaf(x, v, n))
    return x


def votes(x, n):
    counts = [0]*n
    for v in [0, *range(n-1)]:
        counts[leaf(x, v, n) - (n-1)] += 1
    return counts


def panel(h, t, q):
    n, m = 2**h, h+1
    u = 2**(h-t-1)-1
    roots = range(u, u+q)
    conditional, direct, second = [], [], []
    for x in range(1 << (n-1)):
        a = votes(x, n)
        moved = {leaf(x, 2*v+j, n)-(n-1) for v in roots for j in (1, 2)}
        assert len(moved) == 2*q
        assert sum(a[i] == t for i in moved) == q
        c = prod(cos(pi*z/m) for i, z in enumerate(a) if i in moved)
        r = prod(cos(pi*z/m) for i, z in enumerate(a) if i not in moved)
        conditional.append((1-c)*(1+r)/4)

        def value(y):
            w = sum(z*(1-2*((y >> (i+n-1)) & 1)) for i, z in enumerate(a))
            return sin(pi*w/(2*m))

        flip = sum(1 << (i+n-1) for i in moved)
        for data in range(1 << n):
            y = x | (data << (n-1))
            end = apply(y, roots, n, 'ABAB')
            assert end == y ^ flip
            assert apply(y, roots, n, 'AABB') == y
            f = value(y)
            direct.append((f-value(end))**2/4)
            second.append(f*f)
    score = fsum(direct)/len(direct)
    assert abs(score - fsum(conditional)/len(conditional)) < 1e-10
    return dict(h=h, t=t, q=q, inputs=len(direct), reads=q*(2*t+3),
                rounds=t+1, ABAB=round(score, 12), AABB=0,
                V=round(fsum(second)/len(second), 12))


def tables():
    xs = range(8)
    routes = [1 << (1+(x & 1)) for x in xs]
    counts = {}
    for vals in product((-1, 1), repeat=8):
        d = Q(sum((vals[x]-vals[x ^ routes[x]])**2 for x in xs), 32)
        j = Q(0)
        for s in range(1, 8):
            c = Q(sum(vals[x]*(-1)**((s & x).bit_count()) for x in xs), 8)
            # L=4, read probabilities (1,1/2,1/2), B=2.
            load = 2*(s & 1)+(s >> 1).bit_count()
            j += c*c*load/(1+load)
        fixed = [Q(sum((vals[x]-vals[x ^ f])**2 for x in xs), 32) for f in xs]
        assert d <= 2*j <= 4*max(fixed)
        for k in (2, 4):
            best = max(v for i, v in enumerate(fixed) if i.bit_count() <= k)
            key = 'adaptive_' + ('wins' if d > best else 'ties' if d == best else 'loses')
            rec = counts.setdefault(k, dict(adaptive_wins=0, adaptive_ties=0, adaptive_loses=0))
            rec[key] += 1
    return {str(k): v for k, v in counts.items()}


def bounds(h, t):
    m = h+1
    q = ceil(Q(m*m, t*t))
    if q > 2**(h-t-1):
        return dict(h=h, t=t, q=q, feasible=False)
    reads = q*(2*t+3)
    assert (t+1)*reads <= 11*m*m
    moved = exp(-pi*pi*q*t*t/(2*m*m))
    rest = exp(-pi*pi*2**h/(8*m*m))
    # Decimal display only. The proof uses exact exponential expressions.
    return dict(h=h, t=t, q=q, feasible=True, reads=reads, rounds=t+1,
                bound_approx=round((1-moved)*(1-rest)/4, 10))


def run():
    return dict(sign_tables=tables(),
                cubes=[panel(h, t, q) for h in (2, 3) for t in range(1, h)
                       for q in range(1, 1+2**(h-t-1))],
                bounds=[bounds(h, t) for h in (16, 32, 64, 128, 256)
                        for t in (2, isqrt(h), h//2)])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled.')
    print(json.dumps(run(), indent=2))

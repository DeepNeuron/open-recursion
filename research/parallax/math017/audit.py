"""Exact PRE-3117 controls. Inputs and Walsh masks use bit indices."""
from fractions import Fraction as Q
from itertools import product
import json


def walsh(v):
    """Unnormalized coefficients, by splitting the last bit."""
    if len(v) == 1:
        return list(v)
    n = len(v)//2
    a, b = walsh(v[:n]), walsh(v[n:])
    return [x+y for x, y in zip(a, b)] + [x-y for x, y in zip(a, b)]


def edges(v, i):
    return [(v[x]-v[x ^ (1 << i)]) * (-1 if x >> i & 1 else 1)
            for x in range(len(v))]  # twice the partial


def stats(v):
    d = max(j.bit_count() for j, a in enumerate(walsh(v)) if a)
    relevant = sum(any(edges(v, i)) for i in range(len(v).bit_length()-1))
    support = sum(x != 0 for x in v)
    return d, relevant, support


def support_panel(n, alphabet):
    tested = minimum = 0
    for v in product(alphabet, repeat=1 << n):
        if not any(v):
            continue
        d, r, s = stats(v)
        base = 1 << (n-d)
        assert s >= base, v
        if 4*s < 5*base:
            assert s == base and r <= 2*d, v
            minimum += 1
        tested += 1
    return dict(tables=tested, minimum=minimum)


def copies(d, m):
    n = 2*d*m
    values = []
    for x in range(1 << n):
        signs = [1-2*(x >> i & 1) for i in range(n)]
        total = 0
        for j in range(m):
            term = 1
            for i in range(2*d*j, 2*d*(j+1), 2):
                term *= (signs[i]+signs[i+1])//2
            total += term
        values.append(total)  # denominator m
    N = len(values)
    assert sum(values) == 0 and max(map(abs, values)) == m
    V = Q(sum(x*x for x in values), N*m*m)
    assert V == Q(1, m*2**d)
    for i in range(n):
        z = edges(values, i)
        M = Q(sum(x*x for x in z), 4*N*m*m)
        assert M == V/(2*m)
        assert sum(x != 0 for x in z) == N//2**(d-1)
    coeff = walsh(values)
    assert sum(x*x for i, x in enumerate(coeff) if i.bit_count() == d) == V*(N*m)**2
    assert d*d*M/V**2 == d*d*2**(d-1)
    return [d, m]


def blocks():
    # The vertex split. Scale by N = 8 to clear uniform expectations.
    # Boolean half-derivatives have absolute value 0 or 1.
    tested = sharp = 0
    options = [[b for b in range(8) if b >> i & 1] for i in range(3)]
    for v in product((-1, 1), repeat=8):
        if abs(sum(v)) == 8:
            continue
        a = walsh(v)
        degree = max(s.bit_count() for s, c in enumerate(a) if c)
        rows = [[x//2 for x in edges(v, i)] for i in range(3)]
        energy = [sum(x*x for x in row) for row in rows]
        # Index each sign input separately, including both pivot values.
        excluded = sum(u-int(u > 0) for u in energy)
        table = {}
        for i, row in enumerate(rows):
            y = max(range(8), key=lambda x: abs(row[x]))
            for b in options[i]:
                projected = []
                for x in range(8):
                    group = [row[z] for z in range(8) if z & b == x & b]
                    projected.append(Q(sum(group), len(group)))
                L = sum(z*z for z in projected)
                assert L == sum(u*z for u, z in zip(row, projected))
                assert L == Q(sum(c*c for s, c in enumerate(a)
                                  if s >> i & 1 and s & b == s), 8)
                cap = max(map(abs, projected))
                assert abs(row[y]*projected[y]) <= cap
                table[i, b] = L, cap
        for choice in product(*options):
            hits = [table[i, b] for i, b in enumerate(choice)]
            L, peak = (sum(x) for x in zip(*hits))
            congestion = max(sum(b >> j & 1 for b in choice) for j in range(3))
            assert peak <= 10*degree**2*congestion
            # L <= peak * sqrt(max(energy)) + sqrt(excluded * L).
            # For nonnegative L, x and y, L <= sqrt(x)+sqrt(y)
            # iff L^2-x-y <= 0 or its square is at most 4xy.
            x, y = peak**2*max(energy), excluded*L
            gap = L**2-x-y
            assert gap <= 0 or gap**2 <= 4*x*y, (v, choice)
            sharp += int(L > 0 and gap >= 0 and gap**2 == 4*x*y)
            tested += 1
    return dict(systems=tested, positive_equalities=sharp)


def audit():
    sharp = stats([4-2*x.bit_count() for x in range(16)])
    assert sharp == (1, 4, 10)
    return dict(ternary=support_panel(3, (-1, 0, 1)), binary=support_panel(4, (0, 1)),
                boundary=list(sharp), blocks=blocks(), discrepancies=0,
                copies=[copies(d, m) for d in range(2, 7) for m in range(1, 6//d+1)])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(audit(), indent=2, sort_keys=True))

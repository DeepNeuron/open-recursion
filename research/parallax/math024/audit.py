"""Exact PRE-3524 panel. Bit set means a negative sign."""
from collections import Counter
from itertools import combinations, product
import json


def gadget(a, b, c, d):
    return (a*c + b*d + a*d - b*c)//2


def sign(x, i):
    return 1 - 2*((x >> i) & 1)


def role(x):
    s, t = (x >> 4) & 1, (x >> 5) & 1
    order = (s, 2+t, 1-s, 3-t)
    return sum(((x >> j) & 1) << i for i, j in enumerate(order))


ROLES = tuple(role(x) for x in range(64))
TABLE = tuple(gadget(*(sign(x, j) for j in range(4))) for x in range(16))


def walsh(table):
    """Return nonzero coefficients scaled by cube size."""
    a = list(table)
    h = 1
    while h < len(a):
        for i in range(len(a)):
            if not i & h:
                a[i], a[i+h] = a[i]+a[i+h], a[i]-a[i+h]
        h *= 2
    return {i: x for i, x in enumerate(a) if x}


def hidden(f):
    return (all(f[x] == -f[x ^ 3] for x in range(16))
            and all(sum(f[j::4]) == sum(f[4*j:4*j+4]) == 0 for j in range(4)))


def classify(f):
    z = walsh([f[j] for j in ROLES])
    inf = [sum(w*w for m, w in z.items() if m & (1 << i)) for i in range(6)]
    active = [i for i, v in enumerate(inf) if v]
    twins = any(all(((m >> i) ^ (m >> j)) & 1 == 0 for m in z)
                for i, j in combinations(active, 2))
    return max(m.bit_count() for m in walsh(f)), max(m.bit_count() for m in z), max(inf), twins


def partitions(n):
    if not n:
        yield ()
        return
    bit = 1 << (n-1)
    for p in partitions(n-1):
        yield (*p, bit)
        for i, block in enumerate(p):
            yield (*p[:i], block | bit, *p[i+1:])


def collision(weights, p):
    wires = sum(b for b in p if b.bit_count() == 1)
    rows = Counter()
    for mask, weight in weights.items():
        if all(mask & b in (0, b) for b in p):
            rows[mask & wires] += weight
    return wires.bit_count(), sum(v*v for v in rows.values())


def run():
    assert hidden(TABLE) and set(TABLE) == {-1, 1}
    stats = Counter(classify(f) for f in product((-1, 1), repeat=16) if hidden(f))
    assert classify(TABLE) in stats
    z = walsh([TABLE[j] for j in ROLES])
    assert all(v*v % 256 == 0 for v in z.values())
    weights = {m: v*v//256 for m, v in z.items()}
    assert sum(weights.values()) == 16
    counts = Counter(collision(weights, p) for p in partitions(6))
    assert sum(counts.values()) == 203
    assert max(v for _, v in counts) <= 64, counts
    return dict(tables=65536, qualifying=sum(stats.values()),
                groups=[dict(role_degree=r, degree=d, max_inf_units_4096=i,
                             invariant_pair=b, count=c)
                        for (r, d, i, b), c in sorted(stats.items())],
                best_ratio_units_4096=min(d*d*i for _, d, i, b in stats if not b),
                cubic_walsh_units_64={str(m): v for m, v in z.items()},
                partitions=sum(counts.values()),
                violations_eighth=sum(c for (_, v), c in counts.items() if v > 32),
                violations_quarter=sum(c for (_, v), c in counts.items() if v > 64),
                by_external=[dict(external=k, total=sum(c for (j, _), c in counts.items() if j == k),
                                  max_units_256=max(v for j, v in counts if j == k))
                             for k in sorted({j for j, _ in counts})])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), indent=2))

"""Registered MATH-020 panel. All comparisons use integer or rational arithmetic."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import comb, factorial, isqrt, lcm, prod
import json


def falling(n, k):
    return factorial(k)*comb(n, k)


def matched(s):
    n = 16*s*s
    nodes = [0, 1]+[16*i*i for i in range(1, s+1)]
    raw = [Q(1, prod(x-y for y in nodes if x != y)) for x in nodes]
    w = [z/raw[0] for z in raw]
    den = lcm(*[(z/comb(n, x)).denominator for z, x in zip(w, nodes)])
    rows = [int(z*den) for z in w]
    assert all(r % comb(n, x) == 0 and r == z*den for r, x, z in zip(rows, nodes, w))
    total = sum(max(0, r) for r in rows)
    k = max(n, (32*total-1).bit_length())
    copies, pad = divmod(1 << k, total)
    assert 32*pad <= 1 << k
    laws = []
    for sign in (1, -1):
        mass = {x: Q(max(0, sign*r)*copies, 1 << k) for x, r in zip(nodes, rows)}
        mass[n] += Q(pad, 1 << k)
        assert sum(mass.values()) == 1
        laws.append(mass)
    a, b = laws
    assert a[0] > Q(3, 4) and b[0] == 0 and b[1] > Q(3, 4)
    # No hidden floating-point conversion in rounding the public output.
    assert sum(a[x]*x for x in nodes) < n/4
    for j in range(s+1):
        for hits in range(j+1):
            difference = sum((a[x]-b[x])*falling(x, hits)*falling(n-x, j-hits)
                             for x in nodes)
            assert difference == 0, (s, j, hits)
    delta = [sum((a[x]-b[x])*falling(2*x, j) for x in nodes) for j in range(s+2)]
    assert delta[:-1] == [0]*(s+1) and delta[-1]
    at = [sum(m[x]*Q(1, 8)**(2*x) for x in nodes) for m in laws]
    assert at[0] > Q(3, 4) and at[1] <= Q(1, 64)
    return dict(order=s, first_difference=s+1, defects=n, address_exponent=k,
                empty_A_ppm_floor=int(a[0]*10**6), singleton_B_ppm_floor=int(b[1]*10**6),
                response_ppm_floor=[int(z*10**6) for z in at])


def fejer(cap, m, k):
    """Compare endpoint quotient with the finite triangular cosine sum."""
    x = 1-Q(2*k, cap)
    prev, cur = Q(1), x
    acc = Q(m)
    for j in range(1, m):
        acc += 2*(m-j)*cur
        assert prev**2+cur**2-2*x*prev*cur == 1-x*x
        prev, cur = cur, 2*x*cur-prev
    f = Q(1) if k == 0 else (1-cur)/(m*m*(1-x))
    assert f == acc/(m*m)
    assert 0 <= f-int(k == 0) <= Q(cap, m*m)
    return f


def filters():
    rows = []
    for cap in (2, 3, 8, 16, 32, 64, 128):
        m = 1+isqrt(8*cap-1)
        values = [fejer(cap, m, k) for k in range(cap+1)]
        assert values[0] == 1 and max(values[1:]) <= Q(1, 8)
        rows.append([cap, m-1, int(max(values[1:])*10**6)])
    return rows


def cubes():
    chars = [[(-1)**((s & x).bit_count()) for x in range(16)] for s in range(16)]
    tables = 0
    cache = {}
    for plus in combinations(range(16), 8):
        w = [0]+[sum(chars[s][x] for x in plus)**2 for s in range(1, 16)]
        d = max(s.bit_count() for s in range(16) if w[s])
        for blocks in ((3, 12), (5, 10), (9, 6), (15,)):
            cap = d if len(blocks) == 2 else 2*d
            if (blocks, cap) not in cache:
                edges = []
                for b in blocks:
                    bits = [1 << j for j in range(4) if b >> j & 1]
                    edges.extend(a | c for a, c in zip(bits, bits[1:]))
                cut = [sum((e & s).bit_count() == 1 for e in edges) for s in range(16)]
                m = 1+isqrt(8*cap-1)
                vals = [fejer(cap, m, k) for k in range(cap+1)]
                scale = lcm(*(v.denominator for v in vals))
                cache[blocks, cap] = cut, scale, [int(v*scale) for v in vals]
            cut, scale, coeff = cache[blocks, cap]
            keep = sum(w[s] for s in range(16) if not cut[s])
            estimate = sum(w[s]*coeff[cut[s]] for s in range(16) if w[s])
            cells = defaultdict(int)
            for x in range(16):
                cells[tuple(chars[b][x] for b in blocks)] += 1 if x in plus else -1
            assert sum(v*v for v in cells.values())*len(cells) == 4*keep
            assert keep*scale <= estimate <= (keep+8)*scale
        tables += 1
    return dict(tables=tables, partitions=4*tables)


def toy(reverse, leaked):
    # 8 selector sites, four runs of 4 label sites, two signal sites.
    amplitudes = []
    for a in range(16):
        label = sum(15 << (8+4*j) for j in range(4) if a >> j & 1)
        signal = (a & 1 if leaked else a.bit_count()%2) ^ reverse
        for t in range(16):
            sel = sum(3 << (2*j) for j in range(4) if t >> j & 1)
            amplitudes.append((sel | label | (1 << (24+signal)), (-1)**((a & t).bit_count())))
    return amplitudes


def reduced(state, obs):
    # Trace by grouping amplitudes with identical unobserved coordinates.
    env = defaultdict(list)
    for s, v in state:
        env[s & ~obs].append((s & obs, v))
    out = defaultdict(int)
    for row in env.values():
        for i, v in row:
            for j, w in row:
                out[i, j] += v*w
    return {k: v for k, v in out.items() if v}


def traces():
    a, b = (toy(i, False) for i in (0, 1))
    count = 0
    for k in (1, 2, 3):
        for idx in combinations(range(26), k):
            obs = sum(1 << j for j in idx)
            assert reduced(a, obs) == reduced(b, obs), idx
            count += 1
    obs = 3 | (1 << 24)
    assert reduced(toy(0, True), obs) != reduced(toy(1, True), obs)
    return dict(equal_marginals=count, leaked_witness=[0, 1, 24])


def run():
    return dict(laws=[matched(s) for s in (2, 3, 4, 6, 8, 12, 16)],
                cap_order_error_ppm_floor=filters(), cubes=cubes(), traces=traces())


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))

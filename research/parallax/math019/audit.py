"""Exact MATH-019 checks. Run with a stock Python 3.12 interpreter."""
from fractions import Fraction as Q
from itertools import combinations, product
import json
from math import comb, prod


def spectral(n, d, a):
    """Odd derivative on n nonpivot signs. Omit a constant overall factor."""
    def c(j):
        return a**j if 0 < j < d and j % 2 else Q(0)

    norm = sum(comb(n, j) * c(j)**2 / (j+1) for j in range(1, d, 2))
    lost = sum(2 * comb(n-2, j-1) * c(j)**2 / (j+1) for j in range(1, d, 2))
    zz = Q(0)
    for j in range(1, d, 2):
        for k in range(3):
            if 0 <= j-k <= n-2:
                r = j+2-2*k
                zz += comb(2, k)*comb(n-2, j-k)*c(j)*c(r)*2/(2+j+r)
    # Independent contraction by multiplying the row by the sign sum.
    second = Q(0)
    for j in range(0, d+1, 2):
        u, v = j*c(j-1), (n-j)*c(j+1)
        second += comb(n, j)*((u*u/j if j else 0)+2*u*v/(j+1)+v*v/(j+2))
    assert second == n*norm + n*(n-1)*zz
    return norm, 1-2*lost/norm, zz/norm


def lift():
    a = Q(1, 3)
    norm, xx, zz = spectral(3, 4, a)
    # Pivot 0. These coefficients multiply t^(3/2), t^(7/2).
    def row(x):
        y = [x[i]*x[i+1] for i in (2, 4, 6)]
        return x[1]*sum(y), x[1]*prod(y)

    def inner(g, h):
        return (a**4*g[0]*h[0]/4 + a**6*(g[0]*h[1]+g[1]*h[0])/6
                + a**8*g[1]*h[1]/8)

    rows = {x: row(x) for x in product((-1, 1), repeat=8)}
    energy = {x: inner(g, g) for x, g in rows.items()}
    total = sum(energy.values())
    assert total == 256*a*a*norm/2

    def moment(indices):
        return sum(w*prod(x[i] for i in indices) for x, w in energy.items())/total

    for size in range(1, 4):
        for subset in combinations(range(8), size):
            assert moment(subset) == 0, subset
    for i, j in combinations(range(2, 8), 2):
        def flip(x):
            return tuple(-b if k in (i, j) else b for k, b in enumerate(x))
        obs = sum(inner(g, rows[flip(x)]) for x, g in rows.items())/total
        assert obs == (1 if i//2 == j//2 else xx), (i, j, obs)
    for i, j in combinations((2, 4, 6), 2):
        assert moment((i, i+1, j, j+1)) == zz
    return dict(inputs=len(rows), cross_xx=str(xx), logical_zz=str(zz))


def designs():
    lines = [sum(1 << ((i+k) % 7) for k in (0, 1, 3)) for i in range(7)]
    assert all(sum(m >> i & m >> j & 1 for m in lines) == 1
               for i, j in combinations(range(7), 2))
    return (([0]*8+lines)*17+[127], ([1 << i for i in range(7)]*2+[127])*17+[127])


def label(word):
    # Each bit chooses one of two pairs. Distinct labels differ on >=4 sites.
    return sum((12 if word >> i & 1 else 3) << (4*i) for i in range(8))


def payload(defects, orientation):
    bits = sum((5 if defects >> i & 1 else 3) << (4*i) for i in range(7))
    return bits ^ (((1 << 28)-1) if orientation else 0)


def design_stats(rows):
    """Pack all 131072 rows down columns. Selector pairs integrate analytically."""
    tags = [label(r) for r in range(256)]
    assert min((a ^ b).bit_count() for a, b in combinations(tags, 2)) == 4
    words = []
    good = 0
    for u, mask in enumerate(rows):
        w0, w1 = payload(mask, 0), payload(mask, 1)
        assert (w0 ^ w1).bit_count() == 28
        for r in range(256):
            tag = (tags[r] << 28) | (tags[r ^ u] << 60)
            for w in (w0, w1):
                word = w | tag
                assert word.bit_count() == 46
                words.append(word)
                good += ((word ^ (word >> 1)) & ((4**46-1)//3)) == 0
    assert len(set(words)) == len(words) == 2**17
    # A selector assignment contributes uniformly over all subsets of 17 pairs.
    # For payload XX use Hamming distances between columns on these assignments.
    columns = [int.from_bytes(bytes((w >> i) & 1 for w in words), 'little')
               for i in range(92)]
    assert all(c.bit_count() == len(words)//2 for c in columns)
    values = [(a ^ b).bit_count() for a, b in combinations(columns, 2)]
    return Q(good, len(words)), values


def exhaustive():
    chars = [[(-1)**((s & x).bit_count()) for x in range(16)] for s in range(16)]
    pairings = [(3, 12), (5, 10), (9, 6)]
    active = cases = 0
    for plus in combinations(range(16), 8):
        # Squared coefficients in units of 1/64 for balanced truth tables.
        w = [0]+[sum(chars[s][x] for x in plus)**2 for s in range(1, 16)]
        masks = [i for i in range(16) if w[i]]
        assert sum(w) == 64
        d = max(s.bit_count() for s in masks)
        inc = [sum(w[s] for s in masks if s >> i & 1) for i in range(4)]
        overlap = sum(w[s]*w[t]*(s & t).bit_count() for s in masks for t in masks)
        assert overlap == sum(x*x for x in inc) <= max(inc)*d*64
        for a, b in pairings:
            loss = sum(w[s]*((s & a).bit_count()%2+(s & b).bit_count()%2)
                       for s in masks)
            live = w[a]+w[b]+w[15]
            assert 64-loss <= live
            # Direct conditional expectation on the four cells.
            cells = [0]*4
            for x in range(16):
                k = 2*((x & a).bit_count()%2)+(x & b).bit_count()%2
                cells[k] += 1 if x in plus else -1
            assert sum(z*z for z in cells) == live
            assert max(sum((cells[k]-cells[k ^ h])**2 for k in range(4))
                       for h in (1, 2)) == 4*max(w[a]+w[15], w[b]+w[15])
            assert max(w[a], w[b])+w[15] <= max(inc)
            degree = 2 if w[15] else int(bool(live))
            assert 2*degree <= d
            active += live > 0
            cases += 1
    return dict(tables=cases//3, projections=cases, nonconstant=active)


def run():
    small = lift()
    _, xx, zz = spectral(1536, 128, Q(1, 4))
    assert comb(1536, 2)*((1+xx)/2)**180 < Q(1, 1000)
    a, b = (design_stats(r) for r in designs())
    assert a[1] == b[1]
    assert (a[0], b[0]) == (Q(17, 32), 0)
    return dict(lift=small, degree128=dict(cross_xx_floor_1e12=int(xx*10**12),
                logical_zz_floor_1e12=int(zz*10**12), samples=180,
                union_bound_below_one_per_thousand=True),
                fano=dict(payload_comparisons=len(a[1]), addresses_per_side=2**17,
                          physical_signs=126, degree=80, survival=[str(a[0]), str(b[0])]),
                exhaustive=exhaustive())


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))

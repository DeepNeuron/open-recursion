"""PRE-3422. Tiny cubes use exact arithmetic. Scaling rows use Decimal."""
from collections import Counter
from decimal import Decimal as Real, localcontext
from fractions import Fraction as F
from itertools import product
from math import comb, factorial
import json


def transform(a):
    v = list(a)
    step = 1
    while step < len(v):
        for i in range(0, len(v), 2*step):
            for j in range(i, i+step):
                x, y = v[j], v[j+step]
                v[j], v[j+step] = x+y, x-y
        step *= 2
    return v


def routed(x, v, n):
    while v < n-1:
        v = 2*v+1+((x >> v) & 1)
    return v


def block(x, n, width):
    total = sum(1-2*((x >> routed(x, v, n)) & 1) for v in [0, *range(width-1)])
    def word(y, seq):
        for gate in seq:
            y ^= 1 << (0 if gate == 'A' else routed(y, 0, n))
        return y
    end = word(x, 'ABAB')
    assert word(x, 'AABB') == x
    assert (x ^ end) == (1 << routed(x, 1, n)) | (1 << routed(x, 2, n))
    return total, end


def table(t, k, q):
    n, width = 2**(t+1), 2**(k+1)
    bits = 2*n-1
    rows = [block(x, n, width) for x in range(1 << bits)]
    totals, ends = [], []
    for x in range(1 << (q*bits)):
        parts = [rows[(x >> (i*bits)) % (1 << bits)] for i in range(q)]
        totals.append(sum(w for w, _ in parts))
        ends.append(sum(y << (i*bits) for i, (_, y) in enumerate(parts)))
    return totals, ends


def pair_law(k, q):
    # Independent of the switch states. Each losing child at height
    # j ends with j votes. Ignore zero weights and scale by active signs.
    fixed = [j for j in range(1, k) for _ in range(2**(k-j))]
    pairs = Counter()
    for signs in product((-1, 1), repeat=q*(2+len(fixed))):
        u = sum(a*b for a, b in zip(signs, [k, k+2]*q))
        z = sum(a*b for a, b in zip(signs[2*q:], fixed*q))
        pairs[z+u, z-u] += 1
    return pairs


def grid_attack(w, end, radius):
    """Transform each level indicator once. All later changes are integer sums."""
    grid = range(-radius, radius+1, 2)
    size = len(w)
    bit_count = size.bit_length()-1
    level = [(v+radius)//2 for v in w]
    cols = [transform(int(z == v) for z in w) for v in grid]
    masks = { (s.bit_count(), row) for s, row in enumerate(zip(*cols)) if any(row) }
    ordered = sorted(masks, reverse=True)

    def pairs(perm):
        return Counter((level[i], level[j]) for i, j in enumerate(perm)).items()

    loop = pairs(end)
    edges = [pairs(i ^ (1 << j) for i in range(size)) for j in range(bit_count)]
    mass = Counter(level)
    best, winners, qualified, constant = None, 0, 0, 0
    for signs in product((-1, 1), repeat=len(grid)):
        variance = 1-F(sum(signs[i]*m for i, m in mass.items()), size)**2
        if not variance:
            constant += 1
            continue
        def change(edge):
            return F(sum(n for (a, b), n in edge if signs[a] != signs[b]), size)
        if change(loop) < F(1, 8):
            continue
        qualified += 1
        degree = next(d for d, row in ordered if sum(a*b for a, b in zip(row, signs)))
        ratio = degree**2 * max(map(change, edges)) / variance**2
        if best is None or ratio < best:
            best, winners = ratio, 0
        winners += int(ratio == best)
    return dict(grids=2**len(grid), constants=constant, qualified=qualified,
                min_ratio=str(best) if best is not None else None, minimizers=winners)


def tiny(t, k, q):
    w, end = table(t, k, q)
    size, radius = len(w), q*2**(k+1)
    pairs = pair_law(k, q)
    direct = Counter(zip(w, (w[y] for y in end)))
    assert direct == Counter({p: z*size//pairs.total() for p, z in pairs.items()})
    out = []
    for r in (1, 3):
        den = (2*radius)**r
        values = [v if r == 1 else 3*v*(2*radius)**2-4*v**3 for v in w]
        assert sum(values) == 0 and max(map(abs, values)) <= den
        spectrum = transform(values)
        degree = max(i.bit_count() for i, x in enumerate(spectrum) if x)
        assert degree <= (t+2)*r and (r > q or degree == (t+2)*r)
        variance = F(sum(x*x for x in values), size*den**2)
        d = F(sum((x-values[y])**2 for x, y in zip(values, end)), 4*size*den**2)
        influences = [F(sum(z*z for i, z in enumerate(spectrum) if i >> j & 1),
                        (size*den)**2) for j in range(size.bit_length()-1)]
        maximum = max(influences)
        assert maximum <= F(r, radius)**2
        out.append(dict(r=r, degree=degree, V=str(variance), M=str(maximum),
                        D=str(d), R=str(degree**2*maximum/variance**2)))
    return dict(t=t, k=k, q=q, inputs=size, waves=out, attack=grid_attack(w, end, radius))


def odd_order(s, width, k):
    return 2*((s*width)//(2*k))+1


def scale(t, k):
    s, width = 2**(t*t), 2**(k+1)
    q = s*s
    r = odd_order(s, width, k)
    degree = (t+2)*r
    assert r <= q
    with localcontext() as ctx:
        ctx.prec = len(str(q*width))+42
        slope = Real(r)/(q*width)
        def log_cos(a):
            x = slope*a
            # x < 1e-4 in this panel. Preserve the tiny deficit from one.
            assert x < Real('1e-4')
            c = sum((-x*x)**j/factorial(2*j) for j in range(12))
            return c.ln()
        c = (q*(log_cos(k)+log_cos(k+2))).exp()
        rem = (q*sum((2**(k-j)*log_cos(j) for j in range(1, k)), Real(0))).exp()
        d = (1-c)*(1+rem)/4
        variance = (1-c*rem)/2
        err = 3*Real(3).sqrt()*r/(2*q*width*Real(q*width).sqrt())
        return dict(t=t, k=k, log2_s=t*t, exact_degree=str(degree),
                    BM_upper=float(q*(2*t+3)*slope**2), linear_D=float(d),
                    linear_V=float(variance), error_bound=f'{err:.6E}',
                    degree_over_st=float(Real(degree)/(s*t)))


def run():
    return dict(tiny=[tiny(*args) for args in ((1, 1, 1), (1, 1, 2), (2, 1, 1), (2, 2, 1))],
                scale=[scale(t, k) for t in (4, 8, 12, 16, 24, 32) for k in (t, t//2)])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), indent=2))

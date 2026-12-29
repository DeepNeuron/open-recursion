"""PRE-3103. Exact arithmetic on sign cubes and complete set partitions."""
from fractions import Fraction as F
from itertools import product
from math import comb, lcm
from random import Random
import json


def walsh(a):
    out = list(a)
    h = 1
    while h < len(out):
        for i in range(0, len(out), h*2):
            for x in range(i, i+h):
                out[x], out[x+h] = out[x]+out[x+h], out[x]-out[x+h]
        h *= 2
    return out


def sphere(f, z):
    n = len(f).bit_length()-1
    sizes = [comb(n, k) for k in range(n+1)]
    scale = lcm(*sizes)
    levels = [(x ^ z).bit_count() for x in range(len(f))]
    totals = [0]*(n+1)
    for k, y in zip(levels, f):
        totals[k] += y
    return scale, [totals[k]*(scale//sizes[k]) for k in levels]


def spectral(coeff, z, scale):
    # Return |cube| times the scaled projection in vertex coordinates.
    n = len(coeff).bit_length()-1
    bucket = [0]*(n+1)
    signed = [(-1)**((s & z).bit_count()) for s in range(len(coeff))]
    for s, a in enumerate(coeff):
        bucket[s.bit_count()] += signed[s]*a
    return walsh([signed[s]*bucket[s.bit_count()]*(scale//comb(n, s.bit_count()))
                  for s in range(len(coeff))])


def energy(a):
    # Variance times N². Total and first influences times 4N.
    N = len(a)
    edges = [sum((v-a[x ^ (1 << i)])**2 for x, v in enumerate(a))
             for i in range(N.bit_length()-1)]
    return N*sum(v*v for v in a)-sum(a)**2, sum(edges), edges[0]


def partitions(n):
    if n == 0:
        yield ()
        return
    bit = 1 << (n-1)
    for blocks in partitions(n-1):
        yield (*blocks, bit)
        for j, b in enumerate(blocks):
            yield (*blocks[:j], b | bit, *blocks[j+1:])


def component(f, mask):
    # Centered conditional mean in units of 1/N.
    sums = [0]*len(f)
    for x, y in enumerate(f):
        sums[x & mask] += y
    k = mask.bit_count()
    total = sum(f)
    g = [(sums[x & mask] << k)-total for x in range(len(f))]
    peak = max(map(abs, g))
    if peak == 0:
        return 0, 0, F(0)
    v = F(sum(y*y for y in g), len(f))
    q = F(sum(y**4 for y in g), len(f))
    L = F(energy(g)[1], 4*len(f))
    return peak, v, k*v**3/(L*q)


def tables():
    for n in range(1, 4):
        yield from product((-1, 1), repeat=1 << n)
    yield from product((-1, 0, 1), repeat=8)
    rng = Random(31003)
    for _ in range(512):
        yield tuple(rng.choice((-1, 1)) for _ in range(16))


def run():
    counts = dict(tables=0, masks=0, partitions=0, first_bit_mismatches=0,
                  method_failures=0, aggregate_failures=0, bound_failures=0)
    witness = None
    for f in tables():
        counts["tables"] += 1
        N = len(f)
        n = N.bit_length()-1
        coeff = walsh(f)
        for z in range(N):
            counts["masks"] += 1
            scale, p = sphere(f, z)
            if spectral(coeff, z, scale) != [N*y for y in p]:
                raise ArithmeticError(('projection', f, z))
            a = [y*scale for y in f]
            ea, ep, er = map(energy, (a, p, [x-y for x, y in zip(a, p)]))
            if any(ea[j] != ep[j]+er[j] for j in (0, 1)):
                raise ArithmeticError(('conservation', f, z))
            if ea[2] != ep[2]+er[2]:
                counts["first_bit_mismatches"] += 1
                if witness is None:
                    witness = dict(f=list(f), z=z, scale=scale, f_energy=list(ea),
                                   projection=list(ep), residual=list(er))
        # Influence in the same squared units as the component variances.
        M = max(sum(c*c for s, c in enumerate(coeff) if s >> j & 1) for j in range(n))
        data = {b: component(f, b) for b in range(1, N)}
        for partition in partitions(n):
            counts['partitions'] += 1
            b = max((sum(bool(u & s) for u in partition)
                     for s, c in enumerate(coeff) if c), default=0)
            peaks, variances, factors = zip(*(data[u] for u in partition))
            if sum(peaks) > N*4*b*b or sum(variances)**2 > 16*b**4*N**2*M*max(factors):
                raise ArithmeticError(('bounds', f, partition))
    if witness is None:
        raise ArithmeticError("No coordinate discrepancy")
    return dict(counts=counts, first_discrepancy=witness)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))

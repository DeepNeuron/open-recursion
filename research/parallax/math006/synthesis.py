"""Finite parity-coordinate synthesis. Bit labels encode sign vectors."""
from functools import cache, reduce
from fractions import Fraction
from itertools import combinations
from math import factorial, isqrt, prod
from operator import xor


def transform(table):
    a = list(table)
    if not a or len(a) & (len(a)-1):
        raise ValueError('expected a nonempty power of two')
    step = 1
    while step < len(a):
        for j in range(len(a)):
            if j & step:
                a[j-step], a[j] = a[j-step]+a[j], a[j-step]-a[j]
        step *= 2
    return tuple(a)  # Walsh numerators, denominator len(a)


def apply(cols, y):
    return reduce(xor, (v for j, v in enumerate(cols) if y >> j & 1), 0)


def bases(n):
    for b in combinations(range(1, 1 << n), n):
        if all(apply(b, y) for y in range(1, 1 << n)):
            yield b


def transport(a, cols):
    out = [0]*len(a)
    for s, val in enumerate(a):
        j = sum((((s & v).bit_count() & 1) << i) for i, v in enumerate(cols))
        out[j] = val
    return tuple(out)


def partitions(n):
    if n == 0:
        yield ()
        return
    bit = 1 << (n-1)
    for blocks in partitions(n-1):
        yield blocks+(bit,)
        for i, b in enumerate(blocks):
            yield blocks[:i]+(b | bit,)+blocks[i+1:]


def degree(a):
    return max((i.bit_count() for i, v in enumerate(a) if v), default=0)


@cache
def orbits(n, D):
    # Each weight already includes the divisor for averaging the orbit.
    out = []
    for blocks in partitions(n):
        groups = {}
        for s in range(1, 1 << n):
            if s.bit_count() <= D:
                groups.setdefault(tuple((s & b).bit_count() for b in blocks), []).append(s)
        sizes = [b.bit_count() for b in blocks]
        rows = []
        for alpha, masks in groups.items():
            j = sum(alpha)
            count = prod(factorial(m)//factorial(m-a) for m, a in zip(sizes, alpha))
            g2 = max(a*a*(count//m) for a, m in zip(alpha, sizes) if a)
            num = isqrt(factorial(j-1)*g2)
            rows.append((masks, Fraction(num, len(masks)*(12*D)**(j-1))))
        out.append((blocks, rows))
    return out


@cache
def best_projection(a):
    n, D = len(a).bit_length()-1, degree(a)
    if D == 0:
        return Fraction(0), (), 0
    best = None
    for z in range(len(a)):
        signed = tuple(v*(-1)**((z & s).bit_count()) for s, v in enumerate(a))
        for blocks, rows in orbits(n, D):
            gain = sum(scale*sum(signed[s] for s in masks)**2 for masks, scale in rows)
            if best is None or gain > best[0]:
                best = gain, blocks, z
    return best[0]/len(a)**2, best[1], best[2]


def evaluate(a, cols):
    """Assumes a is a Walsh numerator table, cols an invertible basis."""
    transformed = transport(a, cols)
    ell = max(v.bit_count() for v in cols)
    D = degree(transformed)
    cost = ell*D**2
    if cost > 4*degree(a)**2:
        return None
    mass, blocks, flip = best_projection(transformed)
    return dict(basis=cols, degree=D, flip_cost=ell, cost=cost, groups=blocks,
                flip=flip, mass=mass, score=mass**2/(4*cost) if cost else Fraction(0))


def neighbors(b, compound=False):
    if compound:
        return sorted({tuple(sorted(b[:j]+(apply(b, mask),)+b[j+1:]))
                       for j in range(len(b)) for mask in range(1, 1 << len(b))
                       if mask >> j & 1 and mask != 1 << j})
    return sorted({tuple(sorted(b[:j]+(v ^ u,)+b[j+1:]))
                   for j, v in enumerate(b) for u in b if u != v})


def best(a, candidates):
    rows = (evaluate(a, b) for b in candidates)
    return min((r for r in rows if r is not None),
               key=lambda row: (-row['score'], row['basis']), default=None)


def synthesize(table, depth=1, compound=False):
    """One step is registered. Deeper lookahead uses feasible intermediate bases."""
    if depth < 1:
        raise ValueError('lookahead must be positive')
    a = transform(table)
    start = tuple(1 << j for j in range(len(a).bit_length()-1))
    path = [evaluate(a, start)]
    while True:
        visited = frontier = {path[-1]['basis']}
        for _ in range(depth):
            moved = {v for b in frontier for v in neighbors(b, compound)} - visited
            frontier = {b for b in moved if evaluate(a, b) is not None}
            visited = visited | frontier
        chosen = best(a, visited)
        if chosen['score'] <= path[-1]['score']:
            return path
        path.append(chosen)

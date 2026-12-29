"""PRE-3112. Direct interpolation and Walsh masks, integer arithmetic."""
from itertools import product
import json

X = range(8)
BITS = (1, 2, 4)
UNIT = 1536  # makes V/(8d) and all sampled derivatives integral
SUB = [tuple(j for j in X if j & i == j) for i in X]


def sign(x, s):
    return (-1) ** ((x & s).bit_count())


def weights(i, x, r):
    # derivative at r*x/2 of the multilinear vertex interpolant
    for y in X:
        w = sign(y, i) * (UNIT // 32)
        for j in BITS:
            if j != i:
                w *= 2 + r * sign(x ^ y, j)
        yield w


KERNEL = {r: [[tuple(weights(i, x, r)) for x in X] for i in BITS]
          for r in (0, 1, 2, -2)}
CHARS = [tuple(sign(x, s) for x in X) for s in X]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def field(f, r):
    return [[dot(f, row) for row in mat] for mat in KERNEL[r]]


def center(row, b):
    # Eight times the residual after averaging coordinates in b
    cell = SUB[b]
    return [8 * row[x] - (8 // len(cell)) * sum(row[x ^ y] for y in cell)
            for x in X]


def score(rows, b, outside=True):
    # In units of 8 * 8^2 * UNIT^2
    return sum(v*v for i, row in zip(BITS, rows) if not (outside and i & b)
               for v in center(row, b))


def soft(x, a):
    return max(x-a, 0) + min(x+a, 0)


def integrated(slices, b):
    # Six times the score integrated in squared radius. The odd powers
    # cancel on the cube. Recover constant, linear and quadratic terms
    # from the three interpolants at radii 0, 1 and -1.
    total = 0
    for i, rows in zip(BITS, zip(*slices)):
        if i & b:
            continue
        z, p, m = (center(row, b) for row in rows)
        for a, pos, neg in zip(z, p, m):
            assert (pos - neg) % 2 == 0
            u, v = (pos - neg) // 2, (pos + neg) // 2 - a
            total += 6*a*a + 3*(u*u+2*a*v) + 2*v*v
    return total


def check(f):
    spec = [(s, s.bit_count(), (UNIT // 8 * dot(f, CHARS[s]))**2)
            for s in range(1, 8)]
    d = max(j for _, j, w in spec if w)
    v = sum(w for _, _, w in spec)
    a, rem = divmod(v, 8*d*UNIT)
    assert rem == 0
    slices = [field(f, r) for r in (0, 2, -2)]
    ties = invisible = 0
    for b in X:
        want = sum((6 // j) * (s & ~b).bit_count() * w
                   for s, j, w in spec if s & b)
        assert integrated(slices, b) == 512 * want, (f, b, 'integral')
    for r in (1, 2):
        g = field(f, r)
        q = [[soft(x, a) for x in row] for row in g]
        mag = [[abs(x) for x in row] for row in g]
        lost = sum((x-y)**2 for row, clipped in zip(g, q)
                   for x, y in zip(row, clipped))
        assert lost <= a * sum(abs(x) for row in g for x in row)
        raw = [score(g, b) for b in X]
        cuts = [score(q, b) for b in X]
        for b in X:
            terms = [(j, (s & ~b).bit_count(), 512*w*r**(2*j-2)//4**(j-1))
                     for s, j, w in spec if s & b and j >= 2]
            assert raw[b] == sum(k*w for _, k, w in terms), (f, r, b, 'mask')
            mass = sum(j*w for j, _, w in terms)
            avg4 = 4 * sum(raw[c] for c in SUB[b])
            assert avg4 >= len(SUB[b])*mass, (f, r, b, 'thin')
            ties += int(mass > 0 and avg4 == len(SUB[b])*mass)
            assert 4*sum(cuts[c] for c in SUB[b]) >= len(SUB[b])*score(q, b, False)
            ab = score(mag, b)
            assert ab <= raw[b] and cuts[b] <= raw[b] <= 2*cuts[b]+128*lost
            invisible += int(ab == 0 < raw[b])
    return ties, invisible


def audit():
    tables = sharp = blind = 0
    for f in product((-1, 0, 1), repeat=8):
        if len(set(f)) == 1:
            continue
        ties, hidden = check(f)
        tables += 1
        sharp += ties
        blind += hidden
    parity = field([sign(x, 7) for x in X], 2)
    majority = field([1 if x.bit_count() < 2 else -1 for x in X], 2)
    for rows, visible in ((parity, False), (majority, True)):
        ab = score([list(map(abs, row)) for row in rows], 1)
        assert score(rows, 1) > 0 and (ab > 0) == visible
    assert sharp and blind
    return dict(tables=tables, radii=[1/2, 1], sets_per_table=8,
                radial_cases=tables*16, integrated_cases=tables*8,
                positive_quarter_ties=sharp, signed_only=blind, discrepancies=0)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))

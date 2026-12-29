"""Exact three-bit derivative experiment. All edges are measured before gates."""
from functools import lru_cache

# Integer row units. Each differentiation at radius k/4 costs at most
# 2*8^2 in denominators. There are at most three differentiations.
U = 128**3
MIX = ((0, 77), (3, 256), (4, 45))
P = sum(p for _, p in MIX)
DEN = U**2 * P**3 * 8
BITS = (1, 2, 4)


def derivative(row, bit, k):
    """Half-difference followed by vertex interpolation in the other bits."""
    out = [(row[x & ~bit] - row[x | bit]) // 2 for x in range(8)]
    for b in BITS:
        if b != bit:
            out = [((4+k)*v + (4-k)*out[x ^ b]) // 8 for x, v in enumerate(out)]
    return tuple(out)


def measure(g, gate):
    if gate == 'raw':
        return g
    if gate == 'abs':
        return tuple(map(abs, g))
    if gate == 'soft':
        return tuple(max(v-U//4, 0) + min(v+U//4, 0) for v in g)
    raise ValueError(gate)


@lru_cache(maxsize=8192)
def walk(row, available, gate):
    """Pairs of label words and incoming masses, scaled by DEN.

    Average over radii, retaining the actual vertex row at each branch.
    Pad the unused radial draws by their total integer weight.
    """
    weights = {}
    for bit in BITS:
        if not bit & available:
            continue
        for k, prob in MIX:
            g = derivative(row, bit, k)
            energy = sum(v*v for v in g)
            if not energy:
                continue
            edge = (bit,)
            mass = energy * prob * P**(available.bit_count()-1)
            weights[edge] = weights.get(edge, 0) + mass
            if available != bit:
                child = measure(g, gate)
                if min(child) == max(child):
                    continue
                for suffix, value in walk(child, available ^ bit, gate):
                    key = edge + suffix
                    weights[key] = weights.get(key, 0) + prob * value
    return tuple(weights.items())


def experiment(f, gate):
    if len(f) != 8 or any(v not in (-1, 0, 1) for v in f):
        raise ValueError("expected eight ternary values")
    if gate not in ('raw', 'abs', 'soft'):
        raise ValueError(gate)
    return dict(walk(tuple(U*x for x in f), 7, gate))


def summarize(words):
    levels = [0, 0, 0]
    hits = [0]*8
    outside = [0]*8
    for word, value in words.items():
        levels[len(word)-1] += value
        prior = sum(word[:-1])  # distinct powers of two
        for b in range(1, 8):
            if b & word[-1] and not b & prior:
                hits[b] += value
                if prior:
                    outside[b] += value
    return levels, hits, outside

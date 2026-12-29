"""Greedy coverage and deterministic thinning for a finite response field.

Edges (target bit, nonempty controller mask) have nonnegative rational
weights. The target cannot be its own controller. Use integer bit masks.
"""
from fractions import Fraction


def raw_edges(spectrum):
    """Integrated energy, from a map of Walsh masks to rational coefficients."""
    edges = {}
    for mask, coef in spectrum.items():
        if not isinstance(mask, int) or mask < 0:
            raise ValueError("invalid Walsh mask")
        if mask.bit_count() < 2 or not coef:
            continue
        share = Fraction(coef)**2 / mask.bit_count()
        for bit in bits(mask):
            edges[bit, mask ^ bit] = share
    return edges


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def scores(edges, selected):
    """Coverage of controllers, then the part read outside the selected set."""
    coverage = cut = Fraction(0)
    for (target, mask), weight in edges.items():
        if mask & selected:
            coverage += weight
            if not target & selected:
                cut += weight
    return coverage, cut


def conditional(edges, fixed, free):
    """Expected cut keeping fixed bits and tossing fair coins on free bits."""
    value = Fraction(0)
    for (i, mask), weight in edges.items():
        if i & fixed:
            continue
        hit = 1 if fixed & mask else 1 - Fraction(1, 1 << (mask & free).bit_count())
        value += Fraction(weight) * hit / (2 if i & free else 1)
    return value


def discover(edges, budget):
    """Return greedy set, thinned subset, coverage and outside energy."""
    if not isinstance(budget, int) or budget < 0:
        raise ValueError("invalid controller budget")
    candidates = 0
    for (i, mask), w in edges.items():
        if i <= 0 or i & (i-1) or mask <= 0 or i & mask or w < 0:
            raise ValueError("invalid response edge")
        candidates |= mask
    chosen = 0
    for _ in range(min(budget, candidates.bit_count())):
        marginal = {b: Fraction(0) for b in bits(candidates & ~chosen)}
        for (_, mask), w in edges.items():
            if not mask & chosen:
                for b in bits(mask):
                    marginal[b] += w
        bit = max(marginal, key=marginal.get)
        if not marginal[bit]:
            break
        chosen |= bit
    fixed, free = 0, chosen
    for bit in bits(chosen):
        free ^= bit
        if conditional(edges, fixed | bit, free) > conditional(edges, fixed, free):
            fixed |= bit
    coverage, original = scores(edges, chosen)
    cut = scores(edges, fixed)[1]
    if original > cut:
        fixed, cut = chosen, original
    return chosen, fixed, coverage, cut

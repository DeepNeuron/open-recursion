"""Target equivalence classes for the reset heat-flow experiment. Standard library."""
from collections import Counter
from itertools import combinations, product
import json

PROBES = (1, 2, 3)
PAIRS = tuple(combinations(PROBES, 2))
BOUND = 90


def gain(law, d):
    a, b, c = law
    return a + d*d*(b + d*d*c)


def contrast(i, j):
    """Coefficients of (t-i²)(t-j²) in increasing powers of t."""
    return i*i*j*j, -i*i-j*j, 1


def shift(law, step, direction=1):
    return tuple(x + direction*y for x, y in zip(law, step, strict=True))


def weights():
    from fractions import Fraction
    return tuple(Fraction(gain(contrast(i,j), 4), gain(contrast(i,j), d))
                 for d in PROBES for i,j in PAIRS if d not in (i,j))


def laws(n):
    return product(range(n+1), repeat=3)


def census(n=BOUND):
    """Mark the first sufficient budget by grouping observations by target.

    Bit i is set for a singleton or pair that suffices at the current law.
    Distinct laws sharing the same target are not counted as a conflict.
    """
    if n < 1:
        raise ValueError("nontrivial box required")
    flags = bytearray((n+1)**3)
    plans = [(i,) for i in PROBES] + list(PAIRS)
    counts = {}
    for bit, plan in enumerate(plans):
        answers = {}
        for law in laws(n):
            key = tuple(gain(law, d) for d in plan)
            t = gain(law, 4)
            if answers.setdefault(key, t) != t:
                answers[key] = None
        hits = 0
        for row, law in enumerate(laws(n)):
            if answers[tuple(gain(law, d) for d in plan)] is not None:
                flags[row] |= 1 << bit
                hits += 1
        counts[",".join(map(str,plan))] = hits
    # All triples are sufficient by the interpolation identity in Right.lean.
    costs = Counter(1 if f & 7 else 2 if f else 3 for f in flags)
    return {"laws":len(flags), "sufficient_at":counts, "minimum":dict(sorted(costs.items()))}, flags


def result():
    stats, _ = census()
    return dict(box=stats, weights=[str(v) for v in weights()],
                interpolation_norm=str(sum(map(abs,weights()))))


if __name__ == "__main__":
    print(json.dumps(result(),indent=2))

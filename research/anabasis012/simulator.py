"""Separate construction by labelled schedules and forward signal propagation."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations


def worlds():
    seen = set()
    for order in permutations((0, 1, 2)):
        slots = list(combinations((*order, 3), 2))
        for mask in range(1 << len(slots)):
            edges = frozenset(edge for i, edge in enumerate(slots) if mask >> i & 1)
            if edges not in seen:
                seen.add(edges)
                yield order, edges


def pulse(world, source, isolate=False):
    order, edges = world
    active = {source}
    for j in (*order, 3):
        if isolate and j != 3:
            continue
        if any((i, j) in edges for i in active):
            active.add(j)
    return frozenset(active - {source})


def truth(world):
    return frozenset(i for i, j in world[1] if j == 3)


def precedes(world):
    # Unanimous precedence in the linear extensions of the three earlier
    # vertices. Let the sink float too, or every event would precede it.
    schedules = [s for s in permutations(range(4))
                 if all(s.index(i) < s.index(j) for i, j in world[1])]
    return frozenset.intersection(*(frozenset(combinations(s, 2)) for s in schedules))


def oracle(panel, denominator):
    """Group forward outcomes. Integer odds for p = 1/denominator."""
    mass = defaultdict(lambda: defaultdict(int))
    for world, rows in panel:
        weight = (denominator-1)**(9-len(world[1]))
        for mask in range(8):
            key = tuple(row if mask >> i & 1 else None for i, row in enumerate(rows))
            mass[key][truth(world)] += weight
    return {k: {s: Fraction(w, sum(v.values())) for s, w in v.items()}
            for k, v in mass.items()}

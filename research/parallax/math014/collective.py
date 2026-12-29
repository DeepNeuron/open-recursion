"""Compress successful paths. Coordinates are nonnegative integer indices.

Each atom is (selected menu label, first coordinate, assigned later
coordinate, joint mass). Lists may have different widths up to K. A
common integer scale or exact fractions suffice. No eigensolver needed.
"""
from collections import defaultdict
from fractions import Fraction


def _expected4(edges, kept, free):
    """Four times expected success under independent fair thinning."""
    def twice(i):
        return 2 if i in kept else int(i in free)
    return sum(w * (2-twice(i)) * twice(j) for (i, j), w in edges.items())


def select(menu, atoms, budget):
    """Return top coordinates, fixed list and exact unnormalized certificates."""
    if not isinstance(budget, int) or budget < 1:
        raise ValueError("positive integer budget required")
    lists = {b: frozenset(row) for b, row in menu.items()}
    if any(len(row) > budget or any(not isinstance(j, int) or j < 0 for j in row)
           for row in lists.values()):
        raise ValueError("invalid controller list")
    witness = defaultdict(int)
    edges = defaultdict(int)
    for b, i, j, weight in atoms:
        if (b not in lists or not isinstance(i, int) or i < 0 or i in lists[b]
                or j not in lists[b] or not isinstance(weight, (int, Fraction))
                or weight < 0):
            raise ValueError("invalid success atom")
        if weight:
            witness[j] += weight
            edges[i, j] += weight
    top = tuple(sorted(witness, key=lambda j: (-witness[j], j))[:budget])
    kept, free = set(), set(top)
    for bit in top:
        free.remove(bit)
        if _expected4(edges, kept | {bit}, free) > _expected4(edges, kept, free):
            kept.add(bit)
    value = sum(w for (i, j), w in edges.items() if i not in kept and j in kept)
    return top, tuple(sorted(kept)), sum(witness[j] for j in top), value


def pairs(graph, policy):
    """One unit of ordered path mass per squared coefficient, each direction.

    Keys of graph are distinct unordered pairs stored once as (smaller, larger).
    Divide scores by twice the total edge weight to obtain probabilities.
    """
    for (u, v), weight in graph.items():
        if u >= v or weight < 0:
            raise ValueError("expected ordered endpoints and nonnegative mass")
        for i, j in ((u, v), (v, u)):
            if i not in policy[i] and j in policy[i]:
                yield i, i, j, weight

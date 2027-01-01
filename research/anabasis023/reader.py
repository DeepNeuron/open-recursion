"""Static inference. Vertex indices refer to the sorted profiles, never time."""

from itertools import combinations, product
from typing import NamedTuple

VERTICES = tuple(range(5))
PAIRS = tuple(combinations(VERTICES, 2))
TRIPLES = tuple((x, y, z) for x, z in PAIRS for y in VERTICES if y not in (x, z))
Edge = tuple[int, int]
Tree = frozenset[Edge]


class Answer(NamedTuple):
    cost: int
    optima: frozenset[Tree]
    indirect: frozenset[Edge]
    excess: dict[tuple[int, int, int], int]
    universal_line: bool


def _tree(code):
    """Decode a Prüfer sequence, allowing every branching pattern."""
    unused = set(VERTICES)
    edges = []
    while code:
        leaf = min(unused.difference(code))
        edges.append(tuple(sorted((leaf, code[0]))))
        unused.remove(leaf)
        code = code[1:]
    return frozenset([*edges, tuple(sorted(unused))])


def _bypasses(tree):
    # A middle can be avoided exactly when the endpoints survive in one
    # component of the tree after it is removed.
    for y in VERTICES:
        label = list(VERTICES)
        for u, v in tree:
            if y not in (u, v):
                label = [label[u] if old == label[v] else old for old in label]
        for x, z in PAIRS:
            if label[x] == label[z]:
                yield x, y, z


def line(tree):
    # For a spanning tree, maximum degree two is equivalent to a path.
    return all(sum(v in edge for edge in tree) <= 2 for v in VERTICES)


TREES = tuple(_tree(code) for code in product(VERTICES, repeat=3))
BYPASS = {tree: tuple(_bypasses(tree)) for tree in TREES}


def infer(profiles) -> Answer:
    events = frozenset(profiles)
    if len(events) != 5 or any(type(x) is not int or not 0 <= x < 32 for x in events):
        raise ValueError("expected five distinct five-bit profiles")
    words = sorted(events)
    flips = {(i, j): words[i] ^ words[j] for i, j in PAIRS}
    weight = {e: d.bit_count() for e, d in flips.items()}
    costs = {tree: sum(weight[e] for e in tree) for tree in TREES}
    best = min(costs.values())
    optima = frozenset(t for t, cost in costs.items() if cost == best)
    indirect = frozenset(PAIRS).difference(*optima)
    excess = {}
    for tree in sorted(TREES, key=costs.get):
        for triple in BYPASS[tree]:
            excess.setdefault(triple, costs[tree] - best)
        if len(excess) == len(TRIPLES):
            break
    # A line that changes each feature at most once attains all cut
    # lower bounds simultaneously. Distinct profiles force uniqueness.
    universal = False
    if len(optima) == 1:
        tree = next(iter(optima))
        universal = line(tree) and all(
            not (flips[a] & flips[b]) for a, b in combinations(tree, 2)
        )
    return Answer(best, optima, indirect, excess, universal)

"""Unordered simple supports on six variables, with two isomorphism checks."""
from itertools import combinations, permutations, product

from ..comparison.compare import Graph, Node, canonical

V = 'abcdef'
PERMS = [dict(zip(V, p)) for p in permutations(V)]


def edge(i, j):
    if i not in tuple(V) or j not in tuple(V) or i == j:
        raise ValueError('expected two distinct vertices')
    return ''.join(sorted((i, j)))


def support(packs):
    return frozenset(edge(*e) for pack in packs for e in pack)


def image(edges, p):
    return frozenset(edge(p[i], p[j]) for i, j in edges)


def local_maps(left, right):
    """First block to first, second to second, with ONE vertex permutation."""
    return [p for p in PERMS if all(image(s, p) == frozenset(t)
                                   for s, t in zip(left, right, strict=True))]


def rooted(edges, a, b):
    """Point at an oriented edge to keep the existing factorial budget small."""
    if edge(a, b) not in edges:
        raise ValueError('missing distinguished edge')
    nodes = [Node(v, 'left' if v == a else 'right' if v == b else 'variable', 'var')
             for v in V]
    for k in edges:
        # Redundant incidence colours are determined by the pointed structure.
        colour = f'bound/{a in k}/{b in k}'
        nodes.append(Node(k, colour, 'sum_le_two', tuple(('endpoint', i) for i in k)))
    nodes.append(Node('all', 'support', 'set', tuple(('member', k) for k in edges)))
    return Graph('all', tuple(nodes))


def parallax_key(edges):
    """Minimize exact PARALLAX class keys over all oriented edges.
    A graph isomorphism permutes the candidate set. A pointed isomorphism
    remains an isomorphism on forgetting the two distinguished vertices.
    """
    return min(canonical(rooted(edges, a, b))[0]
               for e in sorted(edges) for a, b in (e, e[::-1]))


def tight_solutions(edges):
    # Every variable is incident and nonnegative, so 0..2 is exhaustive.
    if set(''.join(edges)) != set(V):
        raise ValueError('unbounded coordinate')
    solutions = []
    for values in product(range(3), repeat=6):
        w = dict(zip(V, values))
        if all(w[i] + w[j] == 2 for i, j in edges):
            solutions.append(values)
    return solutions


def compare_panel(cases):
    if len(cases) != 4:
        raise ValueError('incomplete capture')
    patches, graphs, keys, solutions = {}, {}, {}, {}
    for name, packs in cases.items():
        if len(packs) != 3 or any(sorted(''.join(s)) != list(V) for s in packs):
            raise ValueError('expected three perfect matchings')
        g = graphs[name] = support(packs)
        if len(g) != 9:
            raise ValueError('expected disjoint blocks')
        patches[name] = list(combinations([support([s]) for s in packs], 2))
        keys[name] = parallax_key(g)
        solutions[name] = tight_solutions(g)
    results = {}
    for a, b in combinations(sorted(cases), 2):
        counts = [len(local_maps(s, t)) for s, t in product(patches[a], patches[b])]
        iso = sum(image(graphs[a], p) == graphs[b] for p in PERMS)
        results[a, b] = (counts, iso, keys[a] == keys[b])
    return solutions, results

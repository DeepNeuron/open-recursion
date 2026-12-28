"""Three finite graph checks. Regions are disjoint pairs in the census."""
from collections import Counter
from itertools import combinations, permutations

from .diagnose import minimum_failure


def quotient_order(n, edges, pairs):
    """Collapse each selected pair to its first member. Return None on a cycle."""
    owner = list(range(n))
    for a, b in pairs:
        owner[b] = a
    needs = {v: set() for v in owner}
    for i, j in edges:
        a, b = owner[i], owner[j]
        if a != b:
            needs[b].add(a)
    order = []
    while needs:
        head = next((v for v, parents in needs.items() if not parents), None)
        if head is None:
            return None
        order.append(head)
        del needs[head]
        for parents in needs.values():
            parents.discard(head)
    return order


def lifted_cycle(n, edges, pairs):
    """Keep original vertices. Reversible links permit equality inside each block."""
    paths = [1 << i for i in range(n)]
    for a, b in edges:
        paths[a] |= 1 << b
    for a, b in pairs:
        paths[a] |= 1 << b
        paths[b] |= 1 << a
    for k in range(n):
        for i in range(n):
            if paths[i] & (1 << k):
                paths[i] |= paths[k]
    # Census pairs are increasing, as are the input edges.
    return any(paths[b] & (1 << a) and (a, b) not in pairs and (b, a) not in pairs
               for a, b in edges)


def direct_schedule(n, edges, pairs):
    """Search original linear extensions for consecutive selected endpoints.

    The panel has an edge a → b inside each region, so the order is forced.
    The common final sink can always be appended last.
    """
    for order in permutations(range(n)):
        pos = [0] * n
        for j, vertex in enumerate(order):
            pos[vertex] = j
        if (all(pos[a] + 1 == pos[b] for a, b in pairs) and
                all(pos[a] < pos[b] for a, b in edges)):
            return order
    return None


def matchings(vertices):
    if not vertices:
        yield ()
        return
    a, *rest = vertices
    for b in rest:
        for tail in matchings([v for v in rest if v != b]):
            yield ((a, b), *tail)


def subsets(items):
    for k in range(len(items) + 1):
        yield from combinations(items, k)


def labelled_rings():
    """Post hoc oracle. Inject all label permutations of the abstract triangle."""
    rings = set()
    for order in permutations(range(6)):
        u, v = order[:3], order[3:]
        pairs = tuple(sorted(zip(u, v)))
        edges = tuple(sorted(pairs + tuple((u[i], v[(i+1) % 3]) for i in range(3))))
        if all(a < b for a, b in edges):
            rings.add((pairs, edges))
    return rings


def census():
    counts = Counter()
    triple_only = set()
    all_edges = tuple(combinations(range(6), 2))
    for pairs in matchings(range(6)):
        edits = list(subsets(pairs))
        extra = [e for e in all_edges if e not in pairs]
        for more in subsets(extra):
            edges = pairs + more
            smallest = None
            for chosen in edits:
                fails = quotient_order(6, edges, chosen) is None
                if fails != lifted_cycle(6, edges, chosen):
                    raise AssertionError((edges, chosen))
                if fails and smallest is None:
                    smallest = len(chosen)
            counts[smallest] += 1
            # Exploratory diagnostic. Compare both cardinality and witness.
            witness = minimum_failure(edges, pairs)
            if (len(witness) or None) != smallest:
                raise AssertionError((edges, pairs, witness, smallest))
            if witness and quotient_order(6, edges, [pairs[i] for i in witness]) is not None:
                raise AssertionError('witness did not produce a cycle')
            if smallest == 3:
                triple_only.add((pairs, tuple(sorted(edges))))
    if triple_only != labelled_rings():
        raise AssertionError('post hoc labelled-ring comparison changed')
    return dict(counts)

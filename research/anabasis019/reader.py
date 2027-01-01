"""Inference conditional on the no-inspection branch retaining its old order."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, permutations

SITES = (1, 2, 4, 8)
ORDERS = tuple(permutations(SITES))
PANEL = (1 << 14) - 1
# At a partial observation, site b matters iff some matching b-flip changes f.
CUBES = {(seen, known): sum(1 << x for x in range(16) if x & seen == known)
         for seen in range(16) for known in range(16) if known & seen == known}


def models(table):
    """Enumerate possibilities using the output table alone, never the old order."""
    changes = {b: sum(1 << x for x in range(16)
                      if ((table >> x) ^ (table >> (x ^ b))) & 1) for b in SITES}
    relevant = {key: sum(b for b in SITES if not key[0] & b and cube & changes[b])
                for key, cube in CUBES.items()}
    for order in ORDERS:
        def route(x):
            seen = 0
            path = []
            for b in order:
                if relevant[seen, seen & x] & b:
                    path.append(b)
                    seen |= b
            return tuple(path)

        counts = tuple(len(route(x)) for x in range(1, 15))
        yield counts, (route(0), route(15))


def select(counts, mask):
    return tuple(n for i, n in enumerate(counts) if mask >> i & 1)


def group(rows, mask=PANEL):
    result = defaultdict(set)
    for counts, target in rows:
        result[select(counts, mask)].add(target)
    return {signature: frozenset(options) for signature, options in result.items()}


def infer(index, receipt):
    """Empty signals an incompatible receipt. Multiple answers require abstention."""
    return index.get(receipt, frozenset())


def project(targets):
    sites = frozenset((sum(a), sum(b)) for a, b in targets)
    outside = frozenset((bool(a & 12), bool(b & 12)) for a, b in sites)
    return targets, sites, outside


def differences(a, b):
    return sum(1 << j for j, (x, y) in enumerate(zip(a, b, strict=True)) if x != y)


@lru_cache(maxsize=32768)
def hit(clauses):
    """Branch on the smallest outstanding difference. All its sites are tried."""
    if not clauses:
        return 0
    first = clauses[0]
    options = []
    while first:
        site = first & -first
        first -= site
        rest = tuple(c for c in clauses if not c & site)
        options.append(site | hit(rest))
    return min(options, key=lambda n: (n.bit_count(), n))


def minimum(index):
    # Distinct receipts can be merged if their entire sets of targets agree.
    clauses = {differences(a, b) for a, b in combinations(index, 2) if index[a] != index[b]}
    minimal = []
    for clause in sorted(clauses, key=lambda n: (n.bit_count(), n)):
        if not any(c & clause == c for c in minimal):
            minimal.append(clause)
    return hit(tuple(minimal))

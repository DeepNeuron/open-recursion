"""Clock-free inference. Vertex 3 is the marked present. A row omits its source."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

PAST = range(3)
NOW = 3
SLOTS = tuple((i, j) for i in PAST for j in range(4) if i != j)


def subsets(items):
    seq = sorted(items)
    for k in range(len(seq)+1):
        yield from map(frozenset, combinations(seq, k))


def closure(edges):
    rows = [set() for _ in range(4)]
    for i, j in edges:
        rows[i].add(j)
    for mid in PAST:
        for i in PAST:
            if mid in rows[i]:
                rows[i].update(rows[mid])
    if any(i in rows[i] for i in PAST):
        raise ValueError("cycle")
    return tuple(map(frozenset, rows[:NOW]))


@lru_cache(None)
def candidates():
    out = []
    for mask in product((False, True), repeat=len(SLOTS)):
        edges = [e for e, bit in zip(SLOTS, mask, strict=True) if bit]
        try:
            rows = closure(edges)
        except ValueError:
            continue
        out.append((rows, frozenset(i for i, j in edges if j == NOW), len(edges)))
    return tuple(out)


def condition(rows, p, replies=()):
    """Missing rows are None, distinct from an observed empty response."""
    if not 0 < p < 1 or not isinstance(p, Fraction):
        raise ValueError("use exact interior probabilities")
    mass = Counter()
    for predicted, parents, size in candidates():
        if any(r is not None and r != s for r, s in zip(rows, predicted, strict=True)):
            continue
        if all((i in parents) == bit for i, bit in replies):
            mass[parents] += p**size * (1-p)**(len(SLOTS)-size)
    if not mass:
        raise ValueError("incompatible evidence")
    z = sum(mass.values())
    return {s: w/z for s, w in mass.items()}


def split(rows):
    """Reduce complete pulse responses to a strict order and a donor interval."""
    if len(rows) != NOW or None in rows:
        raise ValueError("incomplete rows")
    order = frozenset((i, j) for i, row in enumerate(rows) for j in row)
    if any(pair not in SLOTS for pair in order) or closure(order) != tuple(rows):
        raise ValueError("invalid strict order")
    ancestors = frozenset(i for i in PAST if NOW in rows[i])
    optional = frozenset(i for i in ancestors if rows[i] & ancestors)
    return order, ancestors - optional, optional


def factor(rows, p, replies=()):
    """A closed form for complete rows. Does not enumerate hidden graphs."""
    if not isinstance(p, Fraction) or not 0 < p < 1:
        raise ValueError("use exact interior probabilities")
    _, required, free = split(rows)
    for i, bit in replies:
        if i not in free or bit not in (0, 1):
            raise ValueError("expected a fresh isolation of an optional input")
        free = free - {i}
        if bit:
            required = required | {i}
    return {required | s: p**len(s) * (1-p)**len(free-s) for s in subsets(free)}


def resolve(rows, p, isolate):
    """Yield the complete-row distribution and each subsequent revision."""
    replies = ()
    yield replies, factor(rows, p)
    for slot in sorted(split(rows)[2]):
        replies += ((slot, isolate(slot)),)
        yield replies, factor(rows, p, replies)

"""ANABASIS-025. Bit i denotes one fixed (preparation, network) law."""

from functools import lru_cache
from itertools import permutations
from typing import NamedTuple

EDGES = tuple(permutations(range(3), 2))
STATES = tuple((a, b, 6 - a - b) for a in range(7) for b in range(7 - a))
LAWS = tuple((x, g) for x in STATES for g in range(64))
ALL = (1 << len(LAWS)) - 1
BUDGET = tuple(sum(1 << i for i, (_, g) in enumerate(LAWS) if g.bit_count() <= k)
               for k in range(7))
STARTS = {x: (((1 << 64) - 1) << (64 * i)) for i, x in enumerate(STATES)}
LANES = tuple(sum(1 << i for i, (_, g) in enumerate(LAWS) if g >> k & 1)
              for k in range(6))


def fits(start, graph, final):
    for group in range(1, 7):
        gain = sum(final[v] - start[v] for v in range(3) if group >> v & 1)
        arrivals = sum((graph >> k) & 1 for k, (u, v) in enumerate(EDGES)
                       if group >> v & 1 and not group >> u & 1)
        if gain > arrivals:
            return False
    return True


def validate(x):
    if not isinstance(x, tuple) or any(type(v) is not int for v in x) or x not in STARTS:
        raise ValueError("expected a three-bin inventory totalling six")


@lru_cache(maxsize=28)
def support(final):
    validate(final)
    return sum(1 << i for i, (x, g) in enumerate(LAWS) if fits(x, g, final))


@lru_cache(maxsize=28)
def avoiding(final):
    validate(final)
    return tuple(sum(1 << i for i, (x, g) in enumerate(LAWS)
                     if fits(x, g & ~(1 << k), final)) for k in range(6))


def origins(records):
    """Immutable source IDs. A conflicting duplicate is malformed input."""
    rows = {}
    for source, x in records:
        validate(x)
        if source in rows and rows[source] != x:
            raise ValueError("conflicting copies of one origin")
        rows[source] = x
    return tuple(rows.values())


def archive(records, budget):
    """Entry r contains laws contradicting at most r distinct origins."""
    if type(budget) is not int or not 0 <= budget <= 6:
        raise ValueError("invalid lane budget")
    layers = [BUDGET[budget]]
    for x in origins(records):
        compatible = support(x)
        layers = [(lawset & compatible) | (layers[r - 1] if r else 0)
                  for r, lawset in enumerate(layers)] + [layers[-1]]
    return tuple(layers)


class Verdict(NamedTuple):
    laws: int
    movement: bool
    forced: int


def decide(laws, final):
    validate(final)
    possible = laws & support(final)
    if not possible:
        return None
    forced = sum(1 << k for k, mask in enumerate(avoiding(final)) if not possible & mask)
    return Verdict(possible, not (possible & STARTS[final]), forced)


def thresholds(records, budget, final, lane):
    """Least admitted errors for feasibility and for avoidance. None means never."""
    validate(final)
    layers = archive(records, budget)

    def first(mask):
        return next((r for r, laws in enumerate(layers) if laws & mask), None)

    return first(support(final)), first(avoiding(final)[EDGES.index(lane)])

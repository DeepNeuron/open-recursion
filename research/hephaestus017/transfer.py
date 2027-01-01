"""Conditional protection across a cube of comparable cases."""

from itertools import product
import json

SCALE = range(1, 9)
GRID = frozenset(product(SCALE, repeat=2))
YES = {(2, 3), (4, 5), (6, 7)}
NO = {(2, 2), (4, 4), (6, 6), (8, 8)}
TARGET = (3, 7)
NODES = range(8)
BEARER, MEDIUM, LANGUAGE = 1, 2, 4
EDGES = tuple((v, v | b, b) for v in NODES for b in (BEARER, MEDIUM, LANGUAGE)
              if not v & b)


def implies(a, b):
    return a[0] >= b[0] and a[1] <= b[1]


def closure(observed):
    return frozenset(p for p in GRID if any(implies(q, p) for q in observed))


SELF = closure(YES)


def shifted(d):
    if type(d) is not int or d not in range(9):
        raise ValueError("allowance outside 0..8")
    return frozenset((g, h + d) for g, h in SELF if h + d <= 8)


def forced(d, target):
    """If target is None, the sink must take every trade."""
    if target is None:
        return shifted(d)
    if target not in GRID:
        raise ValueError("target outside the grid")
    return frozenset(p for p in shifted(d) if implies(p, target))


def broken(mask, edges=EDGES):
    """Decline on the tail and take on the head violates this implication."""
    return [(u, v, b) for u, v, b in edges if mask & (1 << u) and not mask & (1 << v)]


def cuts(edges=EDGES):
    """Per-cell minima with source declining and destination taking."""
    rows = [broken(mask, edges) for mask in range(256) if mask & 1 and not mask & 128]
    return min(map(len, rows)), min(len({b for _, _, b in row}) for row in rows)


def witness(d, target, shared):
    """For edge pricing change just the sink. For shared pricing change all others."""
    base, removed = shifted(d), forced(d, target)
    return tuple(SELF if not v & BEARER else
                 base - removed if shared or v == 7 else base for v in NODES)


def violations(policy, d):
    """Compare profiles on the common support, indexed by the original self case."""
    shifted(d)  # validate before scanning
    if len(policy) != 8 or any(not row <= GRID for row in policy):
        raise ValueError("expected eight grid policies")
    broken_edges, shared = set(), set()
    for g, h in GRID:
        if h + d > 8:
            continue
        mask = sum(1 << v for v in NODES
                   if (g, h + d if v & BEARER else h) in policy[v])
        for u, v, b in broken(mask):
            broken_edges.add((g, h, u, v))
            shared.add((g, h, b))
    return len(broken_edges), len(shared)


def report():
    edge, shared = cuts()
    rows = []
    for d in range(9):
        denied = len(forced(d, None))
        target = len(forced(d, TARGET))
        rows.append({
            "allowance": d, "protected_at_zero_exceptions": denied,
            "target": {"edge": target * edge, "shared": target * shared},
            "exclude_all": {"edge": denied * edge, "shared": denied * shared},
            "shared_cost_matrix_by_loss_then_gain": [
                [len(forced(d, (g, h))) * shared for g in SCALE] for h in SCALE],
        })
    without = tuple(e for e in EDGES if e[2] != BEARER)
    return {"self_minimum": len(SELF), "edge_and_shared_cuts": [edge, shared],
            "cuts_without_bearer": cuts(without), "cases": rows}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

"""Minimize worst-case probes from response profiles. No episode or owner inputs."""
from functools import lru_cache
from itertools import combinations_with_replacement
import json

# Canonicalize loads from most responsive to least, rows by response count.
ROWS = tuple(tuple(int(i < j) for i in range(3)) for j in range(4))


def adaptive(rows, errors, limit):
    @lru_cache(None)
    def solve(budgets, left):
        live = [i for i, remaining in enumerate(budgets) if remaining >= 0]
        if len(live) == 1:
            return live[0]
        if not live or left == 0:
            return None
        for q in range(len(rows[0])):
            children = []
            for bit in (0, 1):
                after = tuple(max(-1, b - (row[q] != bit))
                              for b, row in zip(budgets, rows, strict=True))
                sub = solve(after, left - 1)
                if sub is None:
                    break  # An empty branch would leave the other state unchanged.
                children.append(sub)
            if len(children) == 2:
                return [q, *children]
        return None

    initial = (errors,)*len(rows)
    for depth in range(limit+1):
        tree = solve(initial, depth)
        if tree is not None:
            return depth, tree
    raise ValueError("no resolving tree within limit")


def fixed(rows, errors, limit):
    """Enumerate multisets. A common permutation preserves transcript collisions."""
    for n in range(limit+1):
        for qs in combinations_with_replacement(range(len(rows[0])), n):
            if all(sum(a[q] != b[q] for q in qs) > 2*errors
                   for i, a in enumerate(rows) for b in rows[:i]):
                return list(qs)
    raise ValueError("no fixed schedule within limit")


def branch(ask):
    """Second construction. Disagreement spends the only allowed error."""
    a, b = ask(1), ask(1)
    if a != b:
        side = ask(1)
        return 2*side + ask(2*side)
    c, d = ask(2*a), ask(2*a)
    return 2*a + (c if c == d else ask(2*a))


def freeze():
    result = {}
    for budget in (0, 1):
        depth, tree = adaptive(ROWS, budget, 9)
        result[str(budget)] = dict(tree=tree, depth=depth, fixed=fixed(ROWS, budget, 9))
    return result


if __name__ == "__main__":
    print(json.dumps(freeze(), sort_keys=True, indent=2))

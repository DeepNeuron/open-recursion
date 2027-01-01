"""Unequal protection costs. Independent recursion and capacity certificates."""

from functools import cache
from itertools import combinations, combinations_with_replacement
import json


def cuts(xs, linked=False):
    """The first identity is always on the left. Optionally keep the second there."""
    for mask in range(1, (1 << len(xs)) - 1, 2):
        if linked and not mask & 2:
            continue
        left = tuple(x for i, x in enumerate(xs) if mask & (1 << i))
        right = tuple(x for i, x in enumerate(xs) if not mask & (1 << i))
        yield mask, left, right


@cache
def need(xs, linked=False):
    """Minimax credits from direct purchases or adaptive splits, no mass formula."""
    best = sum(xs)
    for _, left, right in cuts(xs, linked):
        best = min(best, 1 + max(need(left, linked), need(right)))
    return best


def mass(xs):
    return sum(1 << x for x in xs)


def with_pair(xs, i, j):
    return (xs[i], xs[j]) + tuple(x for k, x in enumerate(xs) if k not in (i, j))


def pair_cost(pair_first):
    x, y, *rest = pair_first
    return (1 << (x+y)) + mass(rest)


def describe(xs, b):
    """Facts common to all full-coverage policies at the supplied urgent budget."""
    if not xs or any(type(c) is not int or c < 1 for c in xs) or type(b) is not int or b < 0:
        raise ValueError("positive protection prices and nonnegative budget required")
    if mass(xs) > 1 << b:
        raise ValueError("no covering plan at this budget")
    pairs = list(combinations(range(len(xs)), 2))
    edges = [(i, j) for i, j in pairs if pair_cost(with_pair(xs, i, j)) <= 1 << b]
    facts, first = [], []
    for mask, l, r in cuts(xs):
        side = [i for i in range(len(xs)) if mask & (1 << i)]
        if all((i in side) == (j in side) for i, j in edges):
            facts.append(side)
        if b and max(mass(l), mass(r)) <= 1 << (b-1):
            first.append(side)
    return {"costs": xs, "budget": b, "direct": sum(xs) <= b, "mass": mass(xs),
            "first_sides": first, "must_separate": [p for p in pairs if p not in edges],
            "forced_facts": facts}


def audit():
    profiles = tests = pairs = 0
    for n in range(1, 8):
        for xs in combinations_with_replacement(range(1, 6), n):
            profiles += 1
            for b in range(9):
                tests += 1
                if (need(xs) <= b) != (mass(xs) <= 1 << b):
                    raise AssertionError((xs, b))
            for i, j in combinations(range(n), 2):
                # Compare minimum budgets, which tests every threshold at once.
                front = with_pair(xs, i, j)
                pairs += 1
                if need(front, True) != (pair_cost(front)-1).bit_length():
                    raise AssertionError((xs, i, j))
    return {"profiles": profiles, "budget_comparisons": tests, "paired_minima": pairs,
            "cases": [describe(xs, b) for xs, b in
                      [((1, 1, 1), 3), ((2, 1, 1), 3), ((2, 2, 1), 4)]]}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

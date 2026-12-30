"""Reconstruct each observation fiber by enumerating physical route sets.

This module has no calls to repair(), no bit transport and no graph search.
"""
from collections import defaultdict
from itertools import combinations, permutations

U = range(3)
SUBSETS = [frozenset(c) for k in range(4) for c in combinations(U, k)]


def code(s):
    return sum(2**i for i in s)


def fibers():
    table = defaultdict(list)
    for p in permutations(U):
        for left in SUBSETS:
            for right in SUBSETS:
                local = frozenset(p[i] for i in right)
                matches = {(i, p[i]) for i in left.intersection(right)}
                for order in permutations(U):
                    for depth in range(3):
                        reply = tuple(p[i] for i in order[:depth])
                        key = (order[:depth], reply, code(left), code(local))
                        table[key].append((p, matches))
    return table


def verify(trials):
    table = fibers()
    checked = 0
    for d in range(3):
        for p, order, x, y, answer, fixed, truth in trials(d):
            key = (order[:d], tuple(p[i] for i in order[:d]), x, y)
            possibilities = dict(table[key])
            results = {bool(v) for v in possibilities.values()}
            predicted = {frozenset({True}): "yes", frozenset({False}): "no"}.get(
                frozenset(results), "unknown")
            if (truth != bool(possibilities[p]) or answer != predicted
                    or fixed != set.intersection(*possibilities.values())):
                raise ValueError((key, answer, fixed))
            checked += 1
    return checked

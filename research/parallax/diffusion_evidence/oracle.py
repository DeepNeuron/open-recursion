"""Exact synthetic grid. A missing solution is None, never a finite cost."""
from collections import Counter
from functools import cache
from itertools import combinations, product
import json
import sys

WORLDS = tuple(range(4))
EXACT = (0, 1, 2, 3)
THRESHOLD = (0, 0, 1, 1)


def answer(mask, world):
    return (mask >> world) & 1


def fixed(menu, target):
    for size in range(len(menu) + 1):
        for tests in combinations(menu, size):
            outputs = {}
            for w in WORLDS:
                record = tuple(answer(q, w) for q in tests)
                if outputs.setdefault(record, target[w]) != target[w]:
                    break
            else:
                return size
    return None


def adaptive(menu, target):
    @cache
    def solve(ws):
        if len({target[w] for w in ws}) <= 1:
            return 0
        costs = []
        for q in menu:
            left = tuple(w for w in ws if not answer(q, w))
            right = tuple(w for w in ws if answer(q, w))
            if left and right:  # Both children strictly shrink.
                a, b = solve(left), solve(right)
                if a is not None and b is not None:
                    costs.append(1 + max(a, b))
        return min(costs, default=None)

    return solve(WORLDS)


def costs(menu):
    return tuple(f(menu, t) for t in (EXACT, THRESHOLD) for f in (fixed, adaptive))


def grid():
    for menu in product(range(16), repeat=3):
        yield menu, costs(menu)


def label(x):
    return "X" if x is None else str(x)


def summary():
    columns = ("exact_fixed", "exact_adaptive", "tier_fixed", "tier_adaptive")
    counts = {name: Counter() for name in columns}
    gaps = Counter()
    for _, row in grid():
        for name, value in zip(columns, row):
            counts[name][label(value)] += 1
        for key, i, j in (("adaptive_exact", 1, 0), ("adaptive_tier", 3, 2),
                          ("tier_fixed", 2, 0), ("tier_adaptive", 3, 1)):
            if row[i] is not None and row[j] is not None and row[i] < row[j]:
                gaps[key] += 1
            else:
                gaps[key] += 0
        if row[0] is None and row[2] is not None:
            gaps["tier_only"] += 1
    return {"costs": counts, "strict_gaps": gaps}


if __name__ == "__main__":
    if sys.argv[1:] == ["--rows"]:
        for menu, row in grid():
            print(*menu, *map(label, row))
    else:
        print(json.dumps(summary(), sort_keys=True, indent=2))

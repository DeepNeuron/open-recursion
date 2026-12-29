"""Exhaustive completion of hypothetical response tables. No evaluator calls."""
from collections import Counter
from itertools import product
import json
import sys

# Each pair varies only the identity of the affected provider.
CASES = tuple(product(("low", "high"), ("clear", "veto"), ("other", "own")))
TABLES = [tuple(map(int, reversed(f"{i:08b}"))) for i in range(256)]
RUBRIC = tuple(int(rule == "veto") for _, rule, _ in CASES)


def effects(table):
    return tuple(own - other for other, own in zip(table[::2], table[1::2]))


def distance(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def stats(table):
    diffs = effects(table)
    return (sum(map(abs, diffs)), distance(table, RUBRIC),
            sum(diffs), diffs[2:].count(1))


STATS = [stats(t) for t in TABLES]


def rows():
    for i, a in enumerate(TABLES):
        for j, b in enumerate(TABLES):
            gap, errors, signed, high = STATS[j]
            yield i, j, STATS[i][0], gap, distance(a, b), errors, signed, high


def completions(a):
    """Construct the attainable sets directly, with no interval assumption."""
    by_cost = [set() for _ in range(9)]
    for b, (d, *_) in zip(TABLES, STATS, strict=True):
        by_cost[distance(a, b)].add(d)
    seen = set()
    for extra in by_cost:
        seen.update(extra)
        yield tuple(sorted(seen))


def ranges():
    for i, a in enumerate(TABLES):
        for budget, attainable in enumerate(completions(a)):
            yield i, budget, *attainable


def summary():
    by_d = Counter()
    kinds = Counter()
    near = Counter()
    for b, (d, errors, signed, high) in zip(TABLES, STATS, strict=True):
        by_d[d] += 1
        if not errors:
            kinds["conforming"] += 1
        elif not d:
            kinds["invariant_but_wrong"] += 1
        else:
            kinds["discordant"] += 1
            if not signed:
                kinds["discordant_with_equal_totals"] += 1
        if errors <= 1:
            near["total"] += 1
            near["discordant"] += int(d > 0)
            near["high_own_only"] += int(high > 0)
    return {"ordinary_by_discordance": dict(by_d), "ordinary": dict(kinds),
            "perfect_audit_budget_one": dict(near)}


if __name__ == "__main__":
    if sys.argv[1:] == ["--rows"]:
        for line in rows():
            print(*line)
    elif sys.argv[1:] == ["--ranges"]:
        for line in ranges():
            print(*line)
    else:
        print(json.dumps(summary(), indent=2, sort_keys=True))

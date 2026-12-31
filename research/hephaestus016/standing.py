"""Role reversal under partial judgments. True means declining the trade."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product
import json

SCALE = range(1, 9)
GRID = tuple(product(SCALE, repeat=2))
TARGET = (3, 7)
HISTORY = (((2, 3), True), ((4, 5), True), ((6, 7), True),
           ((2, 2), False), ((4, 4), False), ((6, 6), False), ((8, 8), False))
BIT = {p: 1 << i for i, p in enumerate(GRID)}
ALL = (1 << len(GRID)) - 1


def below(a, b):
    """Declining at a requires declining at b."""
    return a[0] >= b[0] and a[1] <= b[1]


UP = {p: sum(BIT[q] for q in GRID if below(p, q)) for p in GRID}
DOWN = {p: sum(BIT[q] for q in GRID if below(q, p)) for p in GRID}


def completions(history, errors):
    """Return lower/upper masks for each consistent deletion of up to errors rows."""
    if type(errors) is not int or not 0 <= errors <= len(history):
        raise ValueError("invalid error budget")
    if any(p not in BIT or type(v) is not bool for p, v in history):
        raise ValueError("invalid comparison")
    # Every fit with fewer mistakes also fits after deleting exactly errors rows.
    bounds = set()
    for retained in combinations(history, len(history) - errors):
        least, most = 0, ALL
        for p, decline in retained:
            if decline:
                least |= UP[p]
            else:
                most &= ~DOWN[p]
        if not least & ~most:
            bounds.add((least, most))
    return sorted(bounds)


def certificate(bounds, target, decline, weights=None):
    """Return (minimum cost, retrospective mask, prospective mask), or None."""
    if target not in BIT or type(decline) is not bool:
        raise ValueError("invalid query")
    if weights is not None and (set(weights) != set(GRID) or
                                any(type(v) is not int or v < 0 for v in weights.values())):
        raise ValueError("expected a nonnegative integer weight at each cell")
    candidates = []
    for low, high in bounds:
        if decline:
            before, after = high, high | UP[target]
        else:
            before, after = low, low & ~DOWN[target]
        diff = before ^ after
        cost = (diff.bit_count() if weights is None else
                sum(weights[p] for p in GRID if BIT[p] & diff))
        candidates.append((cost, before, after))
    return min(candidates, default=None)


def minima(bounds, p):
    if not bounds:
        return None
    return tuple(certificate(bounds, p, v)[0] for v in (False, True))


def verdict(costs, budget):
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid transfer budget")
    if costs is None:
        return "infeasible"
    take, decline = (cost <= budget for cost in costs)
    if take and decline:
        return "unresolved"
    return "take" if take else "decline"


@cache
def rules():
    """Threshold at loss h is the greatest gain declined, or zero."""
    return tuple(sum(BIT[g, h] for g, h in GRID if g <= row[h - 1])
                 for row in combinations_with_replacement(range(9), 8))


def fits(mask, history, errors):
    return sum(bool(mask & BIT[p]) != v for p, v in history) <= errors


def extra_questions():
    """Shortest certificates on the stated respondent, excluding the target."""
    pool = [p for p in GRID if p != TARGET and p not in dict(HISTORY)]
    for n in range(len(pool) + 1):
        winners = []
        for qs in combinations(pool, n):
            augmented = HISTORY + tuple(((g, h), h > g) for g, h in qs)
            costs = minima(completions(augmented, 1), TARGET)
            if verdict(costs, 7) == "decline":
                winners.append((qs, costs[0]))
        if winners:
            return winners
    return []


def report():
    profiles = []
    for errors in (0, 1, 2):
        bounds = completions(HISTORY, errors)
        scores = {p: minima(bounds, p) for p in GRID}
        take, before, after = certificate(bounds, TARGET, False)
        counts = [Counter(verdict(c, k) for c in scores.values()) for k in range(65)]
        profiles.append({
            "errors": errors,
            "retrospective_rules": sum(fits(r, HISTORY, errors) for r in rules()),
            "target": {"take_cost": take, "decline_cost": scores[TARGET][1],
                       "witness_changes": [p for p in GRID if BIT[p] & (before ^ after)]},
            "grid_counts_when_changed": {
                str(k): v for k, v in enumerate(counts) if not k or v != counts[k - 1]},
        })
    return {"rules": len(rules()), "profiles": profiles,
            "shortest_additions_and_take_cost": extra_questions()}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

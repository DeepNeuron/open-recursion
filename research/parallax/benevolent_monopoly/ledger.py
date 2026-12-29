"""Offline schedule enumeration. No prefix formula or optimal policy assumed."""
from collections import Counter
from itertools import product
import json
import sys


def simulate(n, builds, c, price):
    """Pay current service first, then finish new portable seats."""
    remaining = n
    spend = 0
    for batch in builds:
        if not 0 <= batch <= min(c, remaining):
            raise ValueError("infeasible build count")
        spend += remaining
        remaining -= batch
        spend += batch * price
    return spend, remaining


def all_costs(n, horizon, c, price):
    best = [None] * (n + 1)
    for builds in product(range(c + 1), repeat=horizon):
        if sum(builds) > n:
            continue
        cost, remaining = simulate(n, builds, c, price)
        q = n - remaining
        if best[q] is None or cost < best[q]:
            best[q] = cost
    return best


def solve(n, costs, fallback):
    feasible = [(cost, q) for q, cost in enumerate(costs)
                if cost is not None and n-q <= fallback]
    return min(feasible, default=None)


def replay(emit=None):
    counts = Counter()
    for n, h, c, p in product(range(7), range(6), range(4), range(6)):
        costs = all_costs(n, h, c, p)
        for s in range(n + 1):
            key = f"{n},{h},{c},{p},{s}"
            for q, cost in enumerate(costs):
                ok = cost is not None and n-q <= s
                counts["targets"] += 1
                counts["feasible_targets"] += ok
                if emit:
                    emit(f"T,{key},{q},{cost if ok else '-'}")
            counts["instances"] += 1
            winner = solve(n, costs, s)
            result = "-,-"
            if winner is not None:
                cost, q = winner
                counts["feasible_instances"] += 1
                counts["strict_savings"] += cost < costs[n-s]
                result = f"{cost},{q}"
            if emit:
                emit(f"G,{key},{result}")
    return dict(counts)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), indent=2, sort_keys=True))

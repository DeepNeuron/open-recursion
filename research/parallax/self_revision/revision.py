"""Exact census and threshold reachability. Bit order is ABCDZ, A most significant."""
import json
from functools import reduce
from operator import and_


def families(n):
    first = 1 << (n - 1)
    candidates = range(first, 2 * first)
    for mask in range(1, 1 << first):
        yield tuple(w for i, w in enumerate(candidates) if mask >> i & 1)


def census(n):
    total = coherent = 0
    for worlds in families(n):
        total += 1
        shared = reduce(and_, worlds)
        coherent += shared in worlds
    return dict(families=total, coherent=coherent, forced_violation=total - coherent)


def debt(x):
    a, b, c, d, z = (int(i) for i in f"{x:05b}")
    return (a != b) + (c != d) + (z != (a != c))


def reach(goal, budget, limit, strict, preserve):
    allowed = [x for x in range(32) if debt(x) <= limit and
               (not preserve or x & ~goal == 0)]
    paths = {0: [0]}
    pending = [0]
    for x in pending:
        for y in allowed:
            if y in paths or (x ^ y).bit_count() > budget:
                continue
            if strict and (y ^ goal).bit_count() >= (x ^ goal).bit_count():
                continue
            if strict and preserve and x & ~y:
                continue  # keep even newly corrected bits
            paths[y] = paths[x] + [y]
            pending.append(y)
    return paths.get(goal)


def peak(goal, budget, strict, preserve):
    return next(k for k in range(4) if reach(goal, budget, k, strict, preserve))


def trace(path, goal):
    return {
        "reports": [f"{x:05b}" for x in path],
        "errors": [(x ^ goal).bit_count() for x in path],
        "violations": [debt(x) for x in path],
        "lost_prior_truths": [(x & ~goal).bit_count() for x in path],
    }


def report():
    # Neither the shared response nor the candidate list sees the second reading.
    worlds = [x for x in range(16, 32) if debt(x) == 0]
    shared = reduce(and_, worlds)
    branches = {}
    for goal in worlds:
        remaining = [x for x in worlds if x & 4 == goal & 4]
        branches[f"{goal:05b}"] = {
            "staged": trace([0, shared, reduce(and_, remaining)], goal),
            "peaks_by_budget": {
                mode: [peak(goal, b, strict, preserve) for b in range(1, 6)]
                for mode, strict, preserve in (
                    ("strict_keep", True, True), ("strict", True, False),
                    ("walk_keep_prior", False, True), ("walk", False, False)
                )
            },
        }
    left, both = worlds
    return {
        "census": {str(n): census(n) for n in range(1, 6)},
        "branches": branches,
        "controls": {
            "shortcut": trace(reach(both, 3, 0, True, False), both),
            "wait_then_replace": trace([0, 0, both], both),
            "false_A": trace([0, shared], 0),
            "omitted_left": trace([0, both], left),
            "harmful_same_debt": trace([0, 0b10110], left),
            "gain_with_loss": trace([0, 0b11111], both),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))

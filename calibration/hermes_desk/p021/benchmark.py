"""Replay a complete contingent design against every compatible synthetic law."""
import argparse
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

from . import protocol as p


def singles(vectors, point):
    return sum(len(group) == 1 for group in p.split(vectors, point).values())


def after_first(case, i):
    """Optimize for singleton leaves, independently for each possible first result."""
    groups = p.split(p.candidates(case), i)
    pool = [j for j in p.CASES[case][2] if j != i]
    values = {y: {j: singles(group, j) for j in pool} for y, group in groups.items()}
    fixed = max(sum(row[j] for row in values.values()) for j in pool)
    second = {y: max(values[y], key=values[y].get) for y in groups if len(groups[y]) > 1}
    return fixed, sum(max(row.values()) for row in values.values()), second


@lru_cache(maxsize=None)
def reference(case):
    vectors = p.candidates(case)
    pool = p.CASES[case][2]
    # Count isolated signatures for all unordered pairs, independent of the tree solver.
    pairs = {}
    for i, j in combinations(pool, 2):
        counts = Counter((v[i], v[j]) for v in vectors)
        pairs[i, j] = sum(n == 1 for n in counts.values())
    plans = {i: after_first(case, i) for i in pool}
    first = max(pool, key=lambda i: plans[i][1])
    fixed = max(pairs, key=pairs.get)
    return dict(truths=len(vectors), pair_sum=sum(pairs.values()), pair_count=len(pairs),
                fixed=pairs[fixed], pair=fixed, adaptive=plans[first][1], first=first,
                second=plans[first][2], no_run=int(len(vectors) == 1))


def check():
    if len(p.symbols()) != 588:
        raise ValueError("Changed search space")
    for case, n in zip(p.CASES, (6, 8, 4, 4, 12, 9), strict=True):
        initial, _, pool = p.CASES[case]
        held = p.holdout(case)
        points = initial + pool + held
        if len(pool) != 10 or sorted(points) != list(range(27)):
            raise ValueError("Invalid partition")
        vs = p.candidates(case)
        if len(vs) != n or len({tuple(v[i] for i in held) for v in vs}) != n:
            raise ValueError("Invalid survivor set")
        ref = reference(case)
        if ref["adaptive"] <= ref["fixed"]:
            raise ValueError("No adaptive advantage")


def evaluate(case, first, second):
    """Score a decision tree with early stopping. Abstain on disputed held-out gaps."""
    pool = p.CASES[case][2]
    vs = p.candidates(case)
    groups = p.split(vs, first) if first in pool else {}
    if not groups or set(second) != {y for y, g in groups.items() if len(g) > 1}:
        raise ValueError("Invalid experiment tree")
    if any(i not in pool or i == first for i in second.values()):
        raise ValueError("Invalid follow-up")
    identified = early = remaining = predicted = 0
    for y, group in groups.items():
        if len(group) == 1:
            early += 1
            leaves = [group]
        else:
            leaves = p.split(group, second[y]).values()
        for leaf in leaves:
            size = len(leaf)
            identified += size == 1
            remaining += size * size
            for i in p.holdout(case):
                if len({v[i] for v in leaf}) == 1:
                    predicted += size
    fixed, possible, _ = after_first(case, first)
    return dict(first=first, second=second, truths=len(vs), early=early, identified=identified,
                runs=2*len(vs)-early, remaining=remaining, predicted=predicted,
                withheld=len(p.holdout(case))*len(vs)-predicted,
                multiple=int(len(second) >= 2), changed=int(len(set(second.values())) > 1),
                same_first=fixed, conditional_ceiling=possible, gain=int(identified > fixed),
                beats_fixed=int(identified > reference(case)["fixed"]))


def totals(rows):
    counts = Counter()
    for row in rows:
        counts.update({k: v for k, v in row.items() if k not in ("first", "second")})
    return dict(counts)


def score(path=p.HERE / "calls.jsonl"):
    check()
    policies, usage = p.replay(path)
    refs = {case: reference(case) for case in p.CASES}
    uniform = sum(Fraction(r["pair_sum"], r["pair_count"]) for r in refs.values()) * len(p.SEATS)
    threshold = dict(uniform=str(uniform), fixed=sum(r["fixed"] for r in refs.values())*len(p.SEATS),
                     adaptive=sum(r["adaptive"] for r in refs.values())*len(p.SEATS))
    arms = {}
    for arm in p.ARMS:
        rows, by_order = {}, {}
        for order in p.ORDERS:
            rows[order] = {s: {c: evaluate(c, *policies[arm, order, c, s]) for c in p.CASES}
                           for s in p.SEATS}
            by_order[order] = totals(r for role in rows[order].values() for r in role.values())
        wins = [(s, c) for s, c in product(p.SEATS, p.CASES)
                if all(rows[o][s][c]["beats_fixed"] for o in p.ORDERS)]
        arms[arm] = dict(rows=rows, orders=by_order, paired_wins=wins,
                         above_uniform=all(r["identified"] > uniform for r in by_order.values()))
    primary = arms["predictions"]
    supported = primary["above_uniform"] and bool(primary["paired_wins"])
    return dict(outcome="supports" if supported else "refutes", usage=usage, references=refs,
                per_order=threshold, arms=arms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

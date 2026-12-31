"""Exploratory fourth locus, with matched frozen controls. Separate from PRE-8468."""
from collections import Counter
from itertools import product
from random import Random
import json
from pathlib import Path

if __package__:
    from .capacity import scores, label
else:
    from capacity import scores, label


def express(g):
    buy, a, b, swap = g
    if buy and swap:
        return buy, b, a
    return buy, a, b


def trial(seed, cost, frozen):
    rng = Random(seed)
    pop = [(0, 1, 1, frozen or 0)] * 64
    for _ in range(60):
        children = []
        for _ in pop:
            pool = [rng.choice(pop) for _ in range(3)]
            child = list(min(pool, key=cost.__getitem__))
            if rng.randrange(4) == 0:
                j = rng.randrange(4)
                if j in (1, 2):
                    child[j] = max(1, min(4, child[j] + rng.choice((-1, 1))))
                elif j == 0 or frozen is None:
                    child[j] ^= 1
            children.append(tuple(child))
        pop = children
    counts = Counter(pop)
    mode = min(counts, key=lambda g: (-counts[g], g))
    return [label(mode), counts[mode], sum(g[-1] for g in pop), cost[mode]]


def layout(curves):
    rows = {}
    for q in (9, 1):
        bills = scores(curves, q)
        cost = {g: bills[express(g)] for g in product((0, 1), range(1, 5), range(1, 5), (0, 1))}
        for arm, frozen in (("default", 0), ("mirror", 1), ("variable", None)):
            data = [trial(seed, cost, frozen) for seed in range(32)]
            rows[str(q) + "_" + arm] = {
                "by_seed": data, "hits": sum(r[3] == min(cost.values()) for r in data)}
    return rows


if __name__ == "__main__":
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    print(json.dumps(layout(report["early_late"]), sort_keys=True, indent=1))

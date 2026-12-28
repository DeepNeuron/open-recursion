"""Exploratory response collapse and duplicate sensitivity. Never sets H-5823."""
import csv
from collections import Counter, defaultdict
from itertools import product

from . import protocol as p, score


def labels(state, world):
    return tuple(p.gold(world, i) ^ (i not in state) for i in range(8))


def describe(data, arm):
    tables = {(s, w): score.table(data, s, w, arm)
              for s, w in product(range(6), range(2))}
    constant = sum(len(set(labels(t, w))) == 1 for (_, w), table in tables.items()
                   for t in table[1:])
    endpoints, reversals = set(), set()
    swaps = Counter()
    first_change = Counter()
    flat = 0
    for x in score.paths(data, arm):
        key = x.seat, x.world, x.masks[-1]
        endpoints.add(key)
        table = tables[x.seat, x.world]
        a, b = (labels(table[i], x.world) for i in (0, key[-1]))
        if len(set(a)) == len(set(b)) == 1 and a != b:
            reversals.add(key)
            swaps[a[0], b[0]] += 1
            flat += len(set(x.visible)) == len(set(x.hidden)) == 1
            first_change[next(m.bit_count() for m in x.masks if table[m] != table[0])] += 1
    print(arm, "constant nonempty bundles /180", constant, "reversals by direction",
          dict(swaps), "flat on both sides", flat, "first change", dict(first_change),
          "distinct reversed endpoints / all endpoints", len(reversals), len(endpoints))


def sensitivity(path, data):
    groups = defaultdict(list)
    with path.open() as f:
        for c, row in zip(p.panel(), csv.DictReader(f), strict=True):
            groups[row["request_sha256"]].append((c, int(row["label"])))
    conflicts = [g for g in groups.values() if len({a for _, a in g}) > 1]
    for g in conflicts:
        print("conflict", g)
        if any(c.arm == "extract" for c, _ in g):
            raise ValueError("cannot change downstream prompts in a fixed replay")
    # Assign one common observed label per conflicting request in all possible ways.
    for choices in product(*(sorted({a for _, a in g}) for g in conflicts)):
        alt = data.copy()
        for g, answer in zip(conflicts, choices, strict=True):
            for c, _ in g:
                alt[c] = answer == p.gold(c.world, c.probe)
        out = score.summarize(list(score.paths(alt, "learned")))
        print(choices, {k: out[k] for k in ("terminal", "delayed", "ties_with_churn")})


if __name__ == "__main__":
    path = score.HERE / "responses.csv"
    data, info = score.load(path)
    if info["invalid"]:
        raise ValueError("binary labels required")
    for arm in p.ARMS:
        describe(data, arm)
    sensitivity(path, data)

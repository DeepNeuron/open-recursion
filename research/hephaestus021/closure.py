"""Finite outer-model checks for PRE-9421. Python standard library only."""
from collections import defaultdict
from itertools import combinations, product
import json


# Complementary pairs are adjacent. Slots 0..3 are shells 3..6.
CHANNELS = ((0, 1), (2, 3), (0, 2), (1, 3), (0, 3), (1, 2),
            (0,), (1,), (2,), (3,))
NAMES = tuple("".join(str(i + 3) for i in c) for c in CHANNELS)
WORLDS = tuple(w for w in product(range(5), repeat=4) if sum(w) <= 4)


def moment(w):
    return 4 + sum(i * n for i, n in enumerate(w, 3))


def assumption(w):
    return moment(w) <= 12


def accurate(w):
    return abs(2 + sum(w) - 3) <= 1


def signals(w):
    return tuple(sum(w[i] for i in group) for group in CHANNELS)


def sources(shared):
    return (0, 0, 1, 1, 2, 2, 3, 4, 5, 6) if shared else tuple(range(10))


def distance(a, b, shared=False):
    """Number of source blocks that must change, for equal-length panels."""
    if len(a) != len(b) or len(a) > len(CHANNELS):
        raise ValueError("panel mismatch")
    return len({s for s, x, y in zip(sources(shared), a, b) if x != y})


def compatible(reading, faults=1, shared=False):
    if len(reading) not in (6, 7, 10) or any(x not in range(5) for x in reading):
        raise ValueError("invalid readout")
    return [w for w in WORLDS
            if distance(signals(w)[:len(reading)], reading, shared) <= faults]


def verdict(cell, predicate):
    if not cell:
        return "inconsistent"
    labels = {predicate(w) for w in cell}
    if len(labels) > 1:
        return "open"
    return "yes" if labels.pop() else "no"


def minima(shared):
    # For each pair, store one bit mask per source on which it differs.
    # A menu separates this pair iff it intersects at least three masks.
    requirements = {"A": set(), "Q": set(), "state": set()}
    for w, v in combinations(WORLDS, 2):
        groups = defaultdict(int)
        for i, (s, a, b) in enumerate(zip(sources(shared), signals(w), signals(v))):
            if a != b:
                groups[s] |= 1 << i
        pattern = tuple(groups.values())
        requirements["state"].add(pattern)
        if assumption(w) != assumption(v):
            requirements["A"].add(pattern)
        if accurate(w) != accurate(v):
            requirements["Q"].add(pattern)

    result = {}
    for target, patterns in requirements.items():
        ordered = sorted(patterns, key=len)
        winners = []
        best = None
        for menu in range(1 << len(CHANNELS)):
            if all(sum(bool(g & menu) for g in p) >= 3 for p in ordered):
                n = menu.bit_count()
                if best is None or n < best:
                    best, winners = n, []
                if n == best:
                    winners.append([c for i, c in enumerate(NAMES) if menu & (1 << i)])
        result[target] = dict(size=best, count=len(winners),
                              example=min(winners) if winners else None)
    return result


def cells(length, shared=False):
    """Direct replacement, without calling distance or filtering on A."""
    out = defaultdict(set)
    ids = sources(shared)[:length]
    for w in WORLDS:
        clean = signals(w)[:length]
        for source in set(ids):
            block = [i for i, s in enumerate(ids) if s == source]
            for values in product(range(5), repeat=len(block)):
                candidate = list(clean)
                for i, v in zip(block, values):
                    candidate[i] = v
                out[tuple(candidate)].add(w)
    return out


def summary(length, shared):
    data = cells(length, shared)
    confusing = set()
    counts = {task: {v: 0 for v in ("yes", "no", "open")} for task in ("A", "Q")}
    for cell in data.values():
        confusing.update(combinations(sorted(cell), 2))
        for task, pred in (("A", assumption), ("Q", accurate)):
            counts[task][verdict(cell, pred)] += 1
    predicted = {(w, v) for w, v in combinations(WORLDS, 2)
                 if distance(signals(w)[:length], signals(v)[:length], shared) <= 2}
    return dict(feasible=len(data), counts=counts, ambiguous_pairs=len(confusing),
                unique_states=sum(len(c) == 1 for c in data.values()),
                confusion_mismatches=sorted(confusing ^ predicted),
                # Pre-filtering on A gives a false positive opportunity in
                # each mixed cell. An empty filtered cell is rejected.
                circular_false_positive_cells=counts["A"]["open"])


def report():
    clean = {w: compatible(signals(w)[:7], 2) for w in WORLDS}
    return {
        "worlds": len(WORLDS),
        "A_true": sum(map(assumption, WORLDS)),
        "Q_true": sum(map(accurate, WORLDS)),
        "A_implies_Q_violations": [w for w in WORLDS if assumption(w) and not accurate(w)],
        "unique_clean_seven_under_two": sum(c == [w] for w, c in clean.items()),
        "panels": {label: {"minima": minima(shared),
                           "six": summary(6, shared), "seven": summary(7, shared)}
                   for label, shared in (("separate", False), ("shared", True))},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))

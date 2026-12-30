"""PRE-9319. The planted dictionary and ground truth stay on this side."""
from collections import Counter
from itertools import product
import json

if __package__:
    from . import relay
else:
    import relay

MASKS = range(8)


def send(x, p):
    return sum(1 << p[i] for i in relay.SLOTS if x & (1 << i))


def classes(depth):
    # Connected components of joint renamings and transcript aliases.
    # All true dictionaries and all probe orders are required.
    worlds = list(product(MASKS, repeat=2))
    parent = {w: w for w in worlds}

    def find(x):
        while x != parent[x]:
            x = parent[x]
        return x

    def link(x, y):
        parent[find(x)] = find(y)

    for x, y in worlds:
        for p in relay.DICTS:
            link((x, y), (send(x, p), send(y, p)))
    for order in relay.DICTS:
        same = {}
        for p in relay.DICTS:
            replies = tuple(p[i] for i in order[:depth])
            for x, y in worlds:
                key = (x, send(y, p), replies)
                link((x, y), same.setdefault(key, (x, y)))
    return sorted({tuple(w for w in worlds if find(w) == k) for k in set(map(find, worlds))})


def trials(depth):
    for p, order in product(relay.DICTS, repeat=2):
        events = tuple((i, p[i]) for i in order[:depth])
        for a, b in product(MASKS, repeat=2):
            answer, fixed = relay.exchange(a, b, events)
            truth = bool(send(a, p) & b)
            yield p, order, a, b, answer, fixed, truth


def census(depth):
    counts = Counter()
    ambiguous = set()
    for p, order, a, b, answer, fixed, truth in trials(depth):
        counts[answer] += 1
        counts["wrong"] += answer != "unknown" and (answer == "yes") != truth
        counts["fixed"] += bool(fixed)
        counts["yes_without_fixed"] += answer == "yes" and not fixed
        if answer == "unknown":
            ambiguous.add(order[0])
    n = len(classes(depth))
    return dict(counts={key: counts[key] for key in
                        ("yes", "no", "unknown", "wrong", "fixed", "yes_without_fixed")},
                blocks=n, predicates=2**n, ambiguous_first_slots=sorted(ambiguous),
                dictionaries=len(relay.repair((i, i) for i in range(depth))))


def corrupt():
    counts = Counter()
    for p, wrong in product(relay.DICTS, repeat=2):
        if p == wrong:
            continue
        for a, b in product(MASKS, repeat=2):
            truth = bool(send(a, p) & b)
            answer, _ = relay.exchange(a, b, ((0, wrong[0]), (1, wrong[1])))
            if answer == "unknown":
                raise ValueError("unexpected abstention on bijective reports")
            counts["correct" if (answer == "yes") == truth else "false_" + answer] += 1
    return dict(counts)


def report():
    features = relay.discover()
    repeated = relay.repair([(0, 0), (0, 0)])
    return dict(depths=[census(i) for i in range(3)], repeated_probe=len(repeated),
                corrupt=corrupt(), features=features, selected=min(features))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))

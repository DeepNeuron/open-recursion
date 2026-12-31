"""PRE-9472. Exact minimax and fixed-batch depths for every labeled chart."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from math import factorial
import json

import alternate

IDX = tuple(range(4))
WORLDS = tuple(permutations(IDX))
EDGES = {w: sum(1 << (4*i + x) for i, x in enumerate(w)) for w in WORLDS}


def family(matrix):
    return tuple(w for w in WORLDS if EDGES[w] & matrix == EDGES[w])


@cache
def ready(worlds, k):
    # A single choice of command must work throughout this observation cell.
    assert worlds
    return all(any(all(w[i] in goal for w in worlds) for i in IDX)
               for goal in combinations(IDX, k))


@cache
def split(worlds, cmds):
    groups = defaultdict(list)
    for w in worlds:
        groups[tuple(w[c] for c in cmds)].append(w)
    return tuple(tuple(v) for v in groups.values())


@cache
def depth(worlds, k):
    if ready(worlds, k):
        return 0
    return 1 + min(max(depth(g, k) for g in groups) for i in IDX
                   if len(groups := split(worlds, (i,))) > 1)


@cache
def batch(worlds, k):
    return next(d for d in range(4) if any(all(ready(g, k) for g in split(worlds, cmds))
                for cmds in combinations(IDX, d)))


def encode(w, q):
    # The teacher can predict the fixed prefix of probes from the wiring.
    return sorted(permutations(w[q:])).index(w[q:])


def decode(prefix, message):
    return prefix + sorted(permutations(set(IDX) - set(prefix)))[message]


def advice(q):
    messages = {encode(w, q) for w in WORLDS}
    # A new command has at most 4, then 3, then 2 possible replies.
    capacity = factorial(4)//factorial(4-q)
    return dict(trials=q, capacity=capacity, minimum=24//capacity,
                messages=len(messages), wrong=sum(
                    decode(w[:q], encode(w, q)) != w for w in WORLDS))


def run():
    counts = {k: Counter() for k in range(1, 5)}
    examples, families = {}, set()
    mismatches, first = 0, None
    feasible = 0
    for mask in range(1 << 16):
        ws = family(mask)
        raw = tuple((mask >> (4*i)) & 15 for i in IDX)
        rows = alternate.supported(raw)
        if bool(ws) != all(rows):
            mismatches += 1
            first = first or [mask, 'feasible']
        if not ws:
            continue
        feasible += 1
        families.add(ws)
        for k in counts:
            a, b = depth(ws, k), batch(ws, k)
            rival = alternate.depths(rows, k)
            if (a, b) != rival or a > b:
                mismatches += 1
                first = first or [mask, k, a, b, rival]
            counts[k][a, b] += 1
            if a < b and k not in examples:
                examples[k] = dict(mask=mask, rows=rows, worlds=len(ws),
                                   adaptive=a, batch=b)
    results = {}
    for k, hist in counts.items():
        results[k] = dict(complete=depth(WORLDS, k),
                          histogram=[dict(adaptive=a, batch=b, matrices=n)
                                     for (a, b), n in sorted(hist.items())],
                          savings=sum(n for (a, b), n in hist.items() if a < b),
                          witness=examples.get(k))
    return dict(feasible=feasible, distinct_families=len(families),
                comparisons=4*feasible, mismatches=mismatches, first=first,
                targets=results, advice=[advice(q) for q in range(4)])


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))

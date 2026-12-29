"""Replay the complete policy trees. Count decisions per hidden path."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path

from . import protocol as p


def replay(path):
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    it = iter(rows)

    def ask(meta, messages, grammar):
        row = next(it, None)
        if not isinstance(row, list) or len(row) != 7 or row[:3] != list(meta):
            raise ValueError("Missing or unbound action")
        if any(type(x) is not int or x < 0 for x in row[4:]):
            raise ValueError("Invalid usage")
        return row[3]

    trees = p.play(ask)
    if next(it, None) is not None or len(rows) > 468:
        raise ValueError("Extra action")
    return trees, dict(calls=len(rows), tests=sum(r[3] in p.DIGITS for r in rows),
                       ms=sum(r[4] for r in rows), in_tokens=sum(r[5] for r in rows),
                       out_tokens=sum(r[6] for r in rows))


def transfer(bank, key, guess):
    """Unseen state changes, including output inversions."""
    hits = 0
    for u, v in p.HELD:
        ref = p.reference(bank, u, v)
        a, b = p.target(bank, key, u), p.target(bank, key, v)
        for j, c in enumerate(guess):
            k = p.NEW.index(c)
            hits += (a[k] != b[k]) == (ref[j] == "1")
    return hits


def follow(bank, key, nodes):
    history = ()
    idle = 0
    while nodes[history] not in p.KEYS:
        digit = nodes[history]
        nxt = history + ((digit, p.read(bank, key, digit)),)
        idle += p.consistent(bank, nxt) == p.consistent(bank, history)
        history = nxt
    guess = nodes[history]
    live = p.consistent(bank, history)
    bits = transfer(bank, key, guess)
    return dict(key=key, history=history, guess=guess, unique=len(live) == 1,
                exact=guess == key, contradicted=guess not in live, tests=len(history),
                idle=idle, held=bits, full=bits == 18)


def fixed(bank):
    counts = Counter()
    for plan in combinations(p.DIGITS, p.BUDGET):
        buckets = Counter(tuple(p.read(bank, k, d) for d in plan) for k in p.KEYS)
        counts[sum(n == 1 for n in buckets.values())] += 1
    return dict(histogram=dict(counts), best=max(counts),
                uniform=str(Fraction(sum(n*f for n, f in counts.items()), sum(counts.values()))))


def balanced(bank, history):
    live = p.consistent(bank, history)
    if len(live) == 1:
        return live[0]
    if len(history) >= p.BUDGET:
        raise ValueError("Balanced policy exhausted its budget")

    def worst(d):
        ones = sum(p.read(bank, k, d) for k in live)
        return max(ones, len(live)-ones)

    return min((d for d in p.DIGITS if d not in dict(history)), key=worst)


def control(bank):
    nodes = {}
    for key in p.KEYS:
        h = ()
        while True:
            action = balanced(bank, h)
            nodes[h] = action
            if action in p.KEYS:
                break
            h += ((action, p.read(bank, key, action)),)
    return nodes


def totals(paths):
    out = {k: sum(r[k] for r in paths) for k in
           ("unique", "exact", "contradicted", "tests", "idle", "held", "full")}
    out["supported"] = sum(r["unique"] and r["exact"] for r in paths)
    out["guessed"] = out["exact"] - out["supported"]
    return out


def score(path=p.HERE / "calls.jsonl"):
    trees, usage = replay(path)
    stats, traces = {}, {}
    for arm in p.ARMS:
        batch = {(s, i): [follow(i, k, trees[s, i, arm]) for k in p.KEYS]
                 for s in p.SEATS for i in range(len(p.BANKS))}
        traces[arm] = [{s: batch[s, i] for s in p.SEATS} for i in range(len(p.BANKS))]
        stats[arm] = dict(
            **totals([r for paths in batch.values() for r in paths]),
            complete=sum(all(r["unique"] for r in paths) for paths in batch.values()),
            roles={s: totals([r for (t, _), paths in batch.items() if t == s for r in paths])
                   for s in p.SEATS},
            banks={b[0]: totals([r for (_, j), paths in batch.items() if i == j for r in paths])
                   for i, b in enumerate(p.BANKS)})
    static = [fixed(i) for i in range(len(p.BANKS))]
    best = len(p.SEATS)*sum(t["best"] for t in static)
    uniform = len(p.SEATS)*sum(Fraction(t["uniform"]) for t in static)
    adaptive = []
    for i in range(len(p.BANKS)):
        nodes = control(i)
        adaptive.append([follow(i, k, nodes) for k in p.KEYS])
    supported = stats["ledger"]["unique"] > max(best, stats["history"]["unique"])
    return dict(outcome="supports" if supported else "refutes", stats=stats, usage=usage,
                static=static, best=best, uniform=str(uniform), balanced=adaptive, traces=traces)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

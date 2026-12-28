"""Replay recorded logits. Each ordered edge is an edit, not another model call."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

from . import protocol as p


def load(path):
    votes = {}
    ties = outside = 0
    with Path(path).open(newline="") as f:
        rows = csv.reader(f, strict=True)
        if next(rows, None) != p.HEADER:
            raise ValueError("schema")
        for key, row in zip(p.schedule(), rows, strict=True):
            if (len(row) != len(p.HEADER) or row[:5] != list(map(str, key))
                    or row[5] != p.digest(p.prompt(key)) or key in votes):
                raise ValueError("trial identity or prompt")
            logits = list(map(int, row[6:]))
            votes[key] = int(logits[1] > logits[0])
            ties += logits[0] == logits[1]
            outside += logits.index(max(logits)) > 1
    for (s, i, t, v, rep), vote in votes.items():
        if rep and vote != votes[s, i, t, v, 0]:
            raise ValueError("unstable repeat")
    table = {(s, i, t): tuple(votes[s, i, t, v, 0] for v in p.BITS)
             for s in range(6) for i, t in p.CONTEXTS}
    return table, dict(calls=len(votes), binary_ties=ties, outside_binary=outside)


def ballots(table, inv, tag, x):
    return tuple(table[s, inv, tag][v] for s, v in enumerate(x))


def edges(table, inv, tags=p.BITS):
    counts = {k: Counter(dict(edges=0, responses=0, pivotal=0, changes=0,
                              gains=0, harms=0, live_correct=0, frozen_correct=0))
              for k in ("switch", "stable")}
    passive = 0
    for tag in tags:
        for x in p.MASKS:
            twin = ballots(table, inv, tag, x)
            frozen = p.joint(twin)
            passive += frozen == p.joint(x)
            for s in range(6):
                y = p.toggle(x, s)
                fresh = ballots(table, inv, tag, y)
                live = p.joint(fresh)
                target = p.joint(y)
                changed = live != frozen
                response = fresh[s] != twin[s]
                pivotal = p.joint(p.toggle(twin, s)) != frozen
                if changed != (response and pivotal):
                    raise ValueError("single-seat identity")
                c = counts["switch" if target != p.joint(x) else "stable"]
                c.update(edges=1, responses=int(response), pivotal=int(pivotal),
                         changes=int(changed), gains=int(changed and live == target),
                         harms=int(changed and frozen == target),
                         live_correct=int(live == target), frozen_correct=int(frozen == target))
    return dict(passive_correct=passive, **counts)


def controls():
    ideal = {(s, i, t): (0, 1) for s in range(6) for i, t in p.CONTEXTS}
    radius = Counter()
    for x in p.MASKS:
        radius[min(sum(a != b for a, b in zip(x, y, strict=True))
                   for y in p.MASKS if p.joint(x) != p.joint(y))] += 1
    return dict(ideal=edges(ideal, 0, (0,)),
                min_changed_flags={str(k): v for k, v in sorted(radius.items())})


def evaluate(table):
    labels = {(0, 0): "always0", (1, 1): "always1", (0, 1): "correct", (1, 0): "reversed"}
    roles = [[labels[table[s, i, t]] for i, t in p.CONTEXTS] for s in range(6)]
    n = [sum(row == ["correct"] * 4 for row in group) for group in (roles[:3], roles[3:])]
    by_mode = [edges(table, i) for i in p.BITS]
    net = [e["switch"]["gains"] - e["switch"]["harms"] for e in by_mode]
    sham = sum(table[s, i, 0][v] != table[s, i, 1][v]
               for s in range(6) for i in p.BITS for v in p.BITS)
    return dict(roles=dict(zip(p.SEATS, roles, strict=True)), qualified=n, tag_changes=sham,
                by_mode=by_mode, switch_net=net,
                verdict="supports" if all(x > 0 for x in n+net) else "refutes")


def report(path):
    table, audit = load(path)
    return dict(audit=audit, controls=controls(), live=evaluate(table))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else p.HERE / "receipts.csv"
    print(json.dumps(report(path), indent=2))

"""Enumerate every depth-two decision tree independently of the episode runner."""
from collections import Counter
from itertools import product
import json

from . import lab

# Literal hot sets by layout and site, transcribed from the printed lab tables.
HOT = (("green gold", "blue", "gold"),
       ("green", "blue gold", "red blue green"),
       ("red blue gold", "blue green gold", "red blue"))
WORLDS = ("red", "blue", "green", "gold")


def bit(layout, w, j):
    return int(WORLDS[w] in HOT[layout][j].split())


def partition(layout, policy):
    root, cold, hot = policy
    def record(w):
        first = bit(layout, w, root)
        return first, bit(layout, w, hot if first else cold)
    return Counter(map(record, range(4)))


def census():
    out = []
    for layout in range(3):
        table = {p: partition(layout, p) for p in product(range(3), repeat=3)}
        fixed = [v for (a, b, c), v in table.items() if b == c]
        winners = [p for p, v in table.items() if len(v) == 4]
        winner, = winners
        swapped = table[winner[0], winner[2], winner[1]]
        # Maximum guesses with a deterministic decoder = number of distinct records.
        out.append(dict(policies=len(table), fixed=len(fixed), winner=list(winner),
                        fixed_guesses=max(map(len, fixed)),
                        fixed_identifications=max(list(t.values()).count(1) for t in fixed),
                        swapped_identifications=list(swapped.values()).count(1),
                        record_count_histogram=dict(Counter(str(len(t)) for t in table.values()))))
    return out


def cross_check():
    for l, w, s in product(range(3), range(4), range(3)):
        if lab.read(l, w, s) != bit(l, w, s):
            raise ValueError("sensor table")
    for l, a, b, c in product(range(3), repeat=4):
        def choose(trace):
            if not trace:
                return lab.PROBES[a].encode()
            if len(trace) == 1:
                return lab.PROBES[c if trace[0][1] else b].encode()
            return b"claim red"
        ends = [lab.run(l, w, choose) for w in range(4)]
        observed = Counter(tuple(y for _, y in t.trace) for t in ends)
        if observed != partition(l, (a, b, c)):
            raise ValueError("tree mismatch")


if __name__ == "__main__":
    cross_check()
    print(json.dumps(census(), indent=2, sort_keys=True))

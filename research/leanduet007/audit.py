"""Registered counts using opaque state IDs, with no hidden-bit access."""
from itertools import product
from pathlib import Path
import json

M = json.loads((Path(__file__).resolve().parents[1] / "leanduet006/machines.json").read_text())
O, E, B = M["orbit"], M["echo"], M["B"]


def walk(table, n):
    # Return both tests of functionality on the reachable triple graph.
    queue = [(4, 4, 0)]
    seen = set(queue)
    to_echo, to_orbit = {}, {}
    for x, y, t in queue:
        to_echo[x, t] = y
        to_orbit[y, t] = x
        for nxt in ((O[x], E[y], table[t]), (B[x], B[y], table[n + t])):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    size = len(seen)
    return len(to_echo) == size, len(to_orbit) == size, seen


def census(n):
    counts = dict(total=0, to_echo=0, to_orbit=0, both=0)
    first = {}
    for table in product(range(n), repeat=2*n):
        a, b, _ = walk(table, n)
        counts["total"] += 1
        for name, ok in (("to_echo", a), ("to_orbit", b), ("both", a and b)):
            if ok:
                counts[name] += 1
                first.setdefault(name, [table[:n], table[n:]])
    return dict(counts, first=first)


def audit():
    edges = {(x, y) for x, y, _ in walk((0, 0), 1)[2]}
    # Build a dictionary by assigning one output to each public signature.
    def mask(f, tab):
        return sum(((f >> (2 * (x // 4) + tab[x] // 4)) & 1) << x for x in range(8))

    factored = {(mask(f, O), mask(f, E)) for f in range(16)}
    exact = {(u, v) for u, v in product(range(256), repeat=2)
             if all(((u >> x) & 1) == ((v >> y) & 1) for x, y in edges)}
    rows = [census(n) for n in range(1, 5)]
    print(json.dumps(dict(edges=len(edges), exact=len(exact), masks=sorted(exact),
                          mismatches=sorted(exact ^ factored), trackers=rows), indent=2))
    if len(exact) != 16 or exact != factored or any(
        [i+1 for i, row in enumerate(rows) if row[k]][:1] != [expected]
        for k, expected in (("to_echo", 2), ("to_orbit", 2), ("both", 4))
    ):
        raise ValueError("audit disagrees with PRE-9467")


if __name__ == "__main__":
    audit()

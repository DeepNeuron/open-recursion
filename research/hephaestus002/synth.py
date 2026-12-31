"""Synthesize from raw examples and a gate alphabet. No target parity as input."""
from itertools import combinations, product
import json

PRICE = (2, 3, 6, 2, 5, 4, 3)
SITES = tuple(range(1, 8))
GATES = tuple((i, j) for i in SITES for j in SITES if i != j)


def bit(i):
    return 1 << (i - 1)


def check(y):
    s = 0
    for i in SITES:
        if y & bit(i):
            s ^= i
    return s


def injections(weight):
    for a, b, c in product(range(2), repeat=3):
        for faults in combinations(SITES, weight):
            yield (85*a) ^ (102*b) ^ (120*c) ^ sum(map(bit, faults))


A, B = (tuple(injections(i)) for i in (1, 2))
DIFF = sorted({a ^ b for a in A for b in B if check(a) == check(b)})


def classify(rows, tolerance):
    return all(sum((r & d).bit_count() % 2 for r in rows) > tolerance for d in DIFF)


def search(sites, depth, tolerance):
    # Each row is one paid detector pulled back through a circuit suffix.
    # Right multiplication by CNOT toggles control in rows containing target.
    initial = tuple(map(bit, sites))
    frontier = {initial: ()}
    seen = {initial}
    for _ in range(depth):
        new = {}
        for rows, suffix in frontier.items():
            touched = 0
            for r in rows:
                touched |= r
            for c, t in GATES:
                if not touched & bit(t):
                    continue
                nxt = tuple(r ^ bit(c) if r & bit(t) else r for r in rows)
                if nxt not in seen:
                    new[nxt] = ((c, t),) + suffix
                    seen.add(nxt)
        frontier = new
    for rows, gates in frontier.items():
        if classify(rows, tolerance):
            return rows, gates
    return None


def forward(y, gates):
    for c, t in gates:
        if y & bit(c):
            y ^= bit(t)
    return y


def collisions(sites, gates, erased=None, syndrome=True):
    mask = sum(bit(i) for i in sites if i != erased)

    def records(examples):
        return {(check(x) if syndrome else None, forward(x, gates) & mask)
                for x in examples}

    return records(A) & records(B)


def discover(k, tolerance):
    def cost(sites):
        return sum(PRICE[i-1] for i in sites)
    panels = sorted(combinations(SITES, k), key=cost)
    for depth in range(5):
        for sites in panels:
            win = search(sites, depth, tolerance)
            if win is None:
                continue
            rows, gates = win
            losses = (None, *sites) if tolerance else (None,)
            conflicts = [len(collisions(sites, gates, i)) for i in losses]
            if any(conflicts):
                raise ValueError((sites, gates, conflicts))
            return dict(sites=sites, read_cost=cost(sites), gates=gates,
                        rows=rows, conflicts=conflicts)
    raise ValueError("missing witness within the search depth")


def report():
    return {name: [discover(k, loss) for k in sizes] for name, loss, sizes in
            [('intact', 0, range(1, 4)), ('protected', 1, range(2, 7))]}


if __name__ == '__main__':
    print(json.dumps(report(), indent=2, sort_keys=True))

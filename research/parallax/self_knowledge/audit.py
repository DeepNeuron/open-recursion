"""Separate brute-force minimization by physical fault, independent of desk.py."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path

WORLD = tuple(product((0, 1), repeat=3))
CHANNELS = tuple(combinations(range(1, 8), 4))
PREDICTIONS = tuple(product((0, 1), repeat=3))


def uptime(state):
    main, reserve, switch = state
    return bool(main or min(reserve, switch))


def remove(state, k, insured=None):
    trial = list(state)
    if insured != k:
        trial[k] = 0
    return uptime(trial)


def target(s):
    return tuple(int(uptime(s) and not remove(s, k)) for k in range(3))


def cost(s, action):
    return sum(not remove(s, k, action) for k in range(3))


@lru_cache(maxsize=None)
def cell_loss(cell):
    labels = [target(s) for s in cell]
    bit = min(sum(sum(x != y for x, y in zip(p, v, strict=True)) for v in labels)
              for p in PREDICTIONS)
    joint = min(sum(p != v for v in labels) for p in PREDICTIONS)
    best = min(sum(cost(s, a) for s in cell) for a in range(3))
    oracle = sum(min(cost(s, a) for a in range(3)) for s in cell)
    return bit, joint, best-oracle


@lru_cache(maxsize=None)
def score(*sensors):
    groups = defaultdict(list)
    for i, s in enumerate(WORLD):
        groups[(uptime(s), *(i in channel for channel in sensors))].append(s)
    return tuple(map(sum, zip(*(cell_loss(tuple(c)) for c in groups.values()), strict=True)))


def matched(u, v):
    for status in (True, False):
        ids = {i for i, state in enumerate(WORLD) if uptime(state) == status}
        # Balance is matched up to polarity separately within each status.
        if len(ids.intersection(u)) not in {len(ids.intersection(v)), len(ids.difference(v))}:
            return False
    return True


def encoder(channel):
    return sum(2**i for i in channel)


def census():
    rows = []
    for u, v in product(CHANNELS, repeat=2):
        a, b, z = score(u), score(v), score(u, v)
        if all(x > y for x, y in zip(a, b, strict=True)):
            direction = "partner"
        elif all(x < y for x, y in zip(a, b, strict=True)):
            direction = "self"
        else:
            direction = "tie" if a == b else "mixed"
        rows.append((encoder(u), encoder(v), int(matched(u, v)), direction, *a, *b, *z))
    return sorted(rows)


def check(rows):
    reference = json.loads(Path(__file__).with_name("census.json").read_text())
    for key in ("all_assignments", "matched"):
        chosen = [r for r in rows if key == "all_assignments" or r[2]]
        exact = [r for r in chosen if not any(r[-3:])]
        proof = reference[key]
        assert len(chosen) == proof["pairs"]
        assert Counter(r[3] for r in chosen) == proof["counts"]
        assert Counter(r[3] for r in exact) == proof["exact"]
        assert list(min(r[:2] for r in exact if r[3] == "partner")) == proof["witness"]
        assert [sum(r[4+k]-r[7+k] for r in chosen) for k in range(3)] == proof["signed"]
    # Try to disprove that the successful partner partitions all
    # distinguish the same live states, up to exchanging signal names.
    success = [r for r in rows if r[2] and r[3] == "partner" and not any(r[-3:])]
    for u, v, *_ in success:
        main_only = {i for i in range(3, 8) if v >> i & 1}
        assert main_only in ({4, 5, 6}, {3, 7})
        assert score(next(c for c in CHANNELS if encoder(c) == u)) == score()
    print("All", len(success), "exact strict wins use one live partner partition")


if __name__ == "__main__":
    rows = census()
    check(rows)
    # Compare all individual losses after the independent optimization.
    import desk
    for u, v, ok, direction, *losses in rows:
        a, b = desk.evaluate((u,)), desk.evaluate((v,))
        assert list(a+b+desk.evaluate((u, v))) == losses
        assert (desk.shape(u) == desk.shape(v)) == bool(ok)
        assert desk.classify(a, b) == direction
    print(len(rows), "assignments agree on matching, all losses and direction")

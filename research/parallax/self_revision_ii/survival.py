"""Exact linear predictions across an uncertain change of channel names."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
import json

OLD = (10, 10, 20, 22)
NOW = (11, 11, 19, 21)
IDS = tuple(range(4))
ALL = tuple(permutations(IDS))  # slot -> old channel
PAIRED = tuple(p for p in ALL if set(p[:2]) == {0, 1})
WEIGHTS = tuple(product((-1, 0, 1), repeat=4))


def families():
    for k in range(1, 5):
        yield from combinations(ALL, k)


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def change(p, now=NOW):
    return tuple(now[p.index(i)] - OLD[i] for i in IDS)


def components(family):
    if not family:
        raise ValueError("At least one alignment is required")
    # Each slot joins every pair of channels it can name.
    groups = [{i} for i in IDS]
    for names in zip(*family):
        touching = [g for g in groups if g.intersection(names)]
        groups = [g for g in groups if g not in touching] + [set.union(*touching)]
    return tuple(sorted(tuple(sorted(g)) for g in groups))


def rank(rows):
    """Rational rank by fraction-free pivoting on the first nonzero column."""
    if not rows or not rows[0]:
        return 0
    pivot = next((r for r in rows if r[0]), None)
    if pivot is None:
        return rank([r[1:] for r in rows])
    return 1 + rank([tuple(a * pivot[0] - b * r[0] for a, b in zip(r[1:], pivot[1:]))
                     for r in rows if r != pivot])


def dimensions(family, now=NOW):
    groups = components(family)
    shifts = [change(p, now) for p in family]
    moved = any(sum(shifts[0][i] for i in g) for g in groups)
    return 4 - rank(shifts), len(groups), len(groups) - int(moved)


@cache
def accurate(p):
    return frozenset(v for v in WEIGHTS if dot(v, change(p)) == 0)


@cache
def expressible(groups):
    return frozenset(v for v in WEIGHTS if all(
        len({v[i] for i in g}) == 1 for g in groups))


def members(family):
    groups = components(family)
    true = frozenset.intersection(*(accurate(p) for p in family))
    replay = expressible(groups)
    return true, replay, true & replay


def solved(family, reuse):
    # Every individual truth space in this family has dimension three.
    truth, _, portable = dimensions(family)
    return (portable if reuse else truth) == 3


@cache
def search(family, reuse):
    """Minimax depth and all optimal first probes. Restricted to PAIRED."""
    if solved(family, reuse):
        return 0, ()
    costs = {}
    for i in IDS:
        blocks = [tuple(p for p in family if p[j] == i) for j in IDS]
        if family not in blocks:
            costs[i] = 1 + max(search(b, reuse)[0] for b in blocks if b)
    best = min(costs.values())
    return best, tuple("ABCD"[i] for i in costs if costs[i] == best)


def census():
    counts = Counter(dimensions(f) for f in families())
    return [dict(truth=t, replay=r, both=b, families=n)
            for (t, r, b), n in sorted(counts.items())]


def report():
    ab = (1, 0, 2, 3)
    cd = (0, 1, 3, 2)
    diff = (1, -1, 0, 0)
    return {
        "dimensions": census(),
        "paired": {
            "changes": [change(p) for p in PAIRED],
            "dimensions": dimensions(PAIRED),
            "truth_probes": search(PAIRED, False),
            "truth_and_replay_probes": search(PAIRED, True),
            "after_each_probe": {
                "ABCD"[i]: [dimensions(tuple(p for p in PAIRED if p[j] == i))
                            for j in IDS if any(p[j] == i for p in PAIRED)]
                for i in IDS
            },
        },
        "controls": {
            "same_future_slot_one_A_minus_B": [diff[p[0]] for p in (IDS, ab)],
            "omit_CD_swap": dimensions((IDS, ab)),
            "C_minus_D_errors_without_and_with_CD_swap": [
                dot((0, 0, 1, -1), change(p)) for p in (IDS, cd)],
            "extra_event_slot_one": dimensions(PAIRED, (12, 11, 19, 21)),
            "known_identity": dimensions((IDS,)),
            "balanced_pair_totals": dimensions(PAIRED, (9, 11, 19, 23)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

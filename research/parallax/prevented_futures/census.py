"""Direct enumeration of latent worlds, independent of the Lean conflict test."""

import json
import sys
from collections import Counter
from itertools import product

GRID = tuple(product(range(3), repeat=2))
PEERS = ((0, 1), (1, 0), (1, 2), (2, 1))
TARGETS = ((1, 1), (2, 0))
LABELS = ("inconsistent", "safe_anyway", "prevented", "ambiguous")


def responses():
    """Generate all 2^8 assignments with a safe origin, then check adjacent edges."""
    edges = [(i, j) for i, (x, y) in enumerate(GRID)
             for j, q in enumerate(GRID) if q in ((x+1, y), (x, y+1))]
    for tail in product(range(2), repeat=8):
        values = (0,) + tail
        if all(values[i] <= values[j] for i, j in edges):
            yield dict(zip(GRID, values))


def mismatch(reports, truth):
    """Return the set of sources contradicted by a world as a three-bit mask."""
    sources = 0
    for report, value in zip(reports, truth, strict=True):
        if report and (report - 1) % 2 != value:
            sources |= 1 << ((report - 1) // 2)
    return sources


def prepare():
    # Cache the small factors of the world product, never a verdict.
    worlds = tuple(responses())
    analogue = {}
    for reports in product(range(7), repeat=4):
        masks = [[set(), set()], [set(), set()]]
        for f in worlds:
            mask = mismatch(reports, [f[p] for p in PEERS])
            for i, t in enumerate(TARGETS):
                masks[i][f[t]].add(mask)
        analogue[reports] = masks
    traces = {r: [mismatch(r, (i, i)) for i in (0, 1)]
              for r in product(range(7), repeat=2)}
    return analogue, traces


ANALOGUE, TRACES = prepare()


def distances(archive):
    """Minimum budgets for safe, catastrophe under joint then split deletions."""
    costs = [3, 3, 3, 3]  # Deleting all three always suffices here.
    for i, trace in enumerate(TRACES[archive[4:]]):
        for outcome, masks in enumerate(ANALOGUE[archive[:4]][i]):
            for analogue in masks:
                joint = (trace | analogue).bit_count()
                split = max(trace.bit_count(), analogue.bit_count())
                costs[outcome] = min(costs[outcome], joint)
                costs[2 + outcome] = min(costs[2 + outcome], split)
    return tuple(costs)


def label(costs, k):
    return LABELS[(costs[0] <= k) + 2 * (costs[1] <= k)]


def rows():
    for archive in product(range(7), repeat=6):
        yield archive, distances(archive)


def report():
    cross = [Counter() for _ in range(3)]
    examples = {}
    reversals = [0, 0]
    for archive, costs in rows():
        for k, counts in enumerate(cross):
            joint, split = label(costs, k), label(costs[2:], k)
            counts[joint, split] += 1
            if joint in LABELS[1:3] and split == "ambiguous":
                examples.setdefault(f"{k}-{joint}", dict(archive=archive, costs=costs))
        for index in (0, 1):
            history = {label(costs[2*index:], k) for k in range(3)}
            reversals[index] += set(LABELS[1:3]) <= history
    return dict(labels=LABELS, tables=sum(1 for _ in responses()),
                joint_rows_split_columns=[[[c[x, y] for y in LABELS] for x in LABELS]
                                          for c in cross],
                reversals_joint_split=reversals, examples=examples)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for a, d in rows():
            print("".join(map(str, a + d)))
    else:
        print(json.dumps(report(), indent=2, sort_keys=True))

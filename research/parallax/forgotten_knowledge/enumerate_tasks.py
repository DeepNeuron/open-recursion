"""Audit the certificate by revealing every future target after preservation."""

import json
import sys
from collections import Counter
from itertools import combinations

MARKS = tuple(x for x in range(128) if x.bit_count() == 4)
BALANCED = tuple(x for x in range(256) if x.bit_count() == 4)


def cells(marks):
    groups = {}
    for i in range(8):
        signature = tuple((m >> i) & 1 for m in marks)
        groups[signature] = groups.get(signature, 0) | (1 << i)
    return tuple(groups.values())


def archives():
    for n in range(4):
        yield from combinations(MARKS, n)


def errors(mask, task):
    positive = (mask & task).bit_count()
    return min(positive, mask.bit_count() - positive)


LOSS = [[errors(mask, task) for task in range(256)] for mask in range(256)]
MINORITY = [min(t.bit_count(), 8 - t.bit_count()) for t in range(256)]


def worst(groups):
    # Test both actions independently at each cell, then maximize over targets.
    out = [0] * 5
    for m, losses in zip(MINORITY, zip(*(LOSS[g] for g in groups)), strict=True):
        out[m] = max(out[m], sum(losses))
    return tuple(out)


def panels():
    gains = {}
    for marks in archives():
        groups = cells(marks)
        losses = worst(groups)
        gain = gains[marks] = 4 - losses[4]
        previous = [gains[p] for p in combinations(marks, len(marks)-1)] if marks else []
        robust = min([gain, *previous])
        # For a fixed odd cell take its indicator or its complement.
        for group in groups:
            if group.bit_count() % 2 and max(
                    min((group ^ t).bit_count(), 8 - (group ^ t).bit_count())
                    for t in BALANCED) >= 4:
                raise AssertionError((marks, group))
        yield marks, groups, losses, gain, robust, previous


def menu(groups):
    """Each nonempty subset of the 16 cell policies, with no task leakage."""
    policies = [sum(s) for n in range(5) for s in combinations(groups, n)]
    coverage = []
    for gain in range(1, 5):
        hits = [sum(1 << i for i, t in enumerate(BALANCED) if (p ^ t).bit_count() <= 4-gain)
                for p in policies]
        covered = [0] * (1 << len(policies))
        witnesses = Counter()
        for subset in range(1, len(covered)):
            last = subset & -subset
            covered[subset] = covered[subset - last] | hits[last.bit_length()-1]
            if covered[subset].bit_count() == len(BALANCED):
                witnesses[subset.bit_count()] += 1
        coverage.append(witnesses)
    full = max([0] + [i for i, c in enumerate(coverage, 1) if c])
    return dict(full_gain=full, min_positive=min(coverage[0], default=None),
                min_full=min(coverage[full-1]) if full else 1,
                menus_per_gain_threshold=coverage)


def report():
    stats = []
    profiles = {}
    for n in range(4):
        stats.append([dict(scores=Counter(), best=None, example=None, pure_synergy=0)
                      for _ in range(2)])
    for marks, groups, _, gain, robust, previous in panels():
        n = len(marks)
        if n == 2:
            profiles.setdefault(tuple(sorted(g.bit_count() for g in groups)), groups)
        for row, gross in zip(stats[n], (gain, robust), strict=True):
            score = 2*gross - n
            row["scores"][score] += 1
            if row["best"] is None or score > row["best"]:
                row.update(best=score, example=marks)
            if n == 3 and score > 0 and not any(previous):
                row["pure_synergy"] += 1
    return dict(by_size_then_budget=stats, menus={str(p): menu(g) for p, g in profiles.items()})


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        for marks, _, losses, gain, robust, _ in panels():
            print(*marks, *losses, gain, robust)
    else:
        print(json.dumps(report(), indent=2, sort_keys=True))

"""Supplement. Exact message prices when more than one output is acceptable.

Enumerate final answer sheets on the still-unprobed part of the machine.
This search allows arbitrary message cells, including non-rectangular ones.
"""
from functools import cache
from itertools import combinations, permutations, product
from math import factorial
import json


@cache
def sheets(r, k):
    # These goals deliberately avoid all previously observed outputs.
    actions = tuple(range(r))
    goals = tuple(combinations(actions, k))
    worlds = tuple(permutations(actions))
    masks = {}
    for sheet in product(actions, repeat=len(goals)):
        mask = sum(1 << i for i, w in enumerate(worlds)
                   if all(w[c] in goal for c, goal in zip(sheet, goals)))
        if mask:
            masks.setdefault(mask, sheet)
    return goals, worlds, masks


@cache
def lesson(r, k):
    goals, worlds, masks = sheets(r, k)
    capacity = max(m.bit_count() for m in masks)
    bound = (factorial(r) + capacity - 1)//capacity
    full = (1 << len(worlds))-1

    # Find an actual cover meeting the counting lower bound. Fail if
    # the bound alone is inconclusive. A message chooses one sheet.
    @cache
    def cover(left, slots):
        if not left:
            return ()
        if slots*capacity < left.bit_count():
            return None
        witness = left & -left
        for m in sorted(masks, key=lambda a: -(a & left).bit_count()):
            if witness & m:
                tail = cover(left & ~m, slots-1)
                if tail is not None:
                    return (m,) + tail
        return None

    chosen = cover(full, bound)
    assert chosen is not None and len(chosen) == bound
    return capacity, tuple(masks[m] for m in chosen)


def verify(q, k):
    r = 4-q
    goals, ws, _ = sheets(r, k)
    capacity, advice = lesson(r, k)
    wrong = checks = 0
    for wiring in permutations(range(4)):
        # A fully informed teacher predicts the answers to a FIXED prefix.
        # The message is sent before the learner performs those trials.
        suffix = wiring[q:]
        local = tuple(sorted(suffix).index(x) for x in suffix)
        index = next(i for i, sheet in enumerate(advice)
                     if all(local[c] in g for c, g in zip(sheet, goals)))
        observed = wiring[:q]
        rest = sorted(set(range(4)) - set(observed))
        for g in combinations(range(4), k):
            checks += 1
            c = next((j for j, x in enumerate(observed) if x in g), None)
            if c is None:
                goal = tuple(rest.index(x) for x in g)
                c = q + advice[index][goals.index(goal)]
            wrong += wiring[c] not in g
    assert len(ws) == factorial(r)
    return dict(max_per_leaf=capacity, messages=len(advice), decisions=checks,
                wrong=wrong, sheets=advice)


if __name__ == '__main__':
    print(json.dumps({k: [verify(q, k) for q in range(4)]
                      for k in range(1, 5)}, indent=2))

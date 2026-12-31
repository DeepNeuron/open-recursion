"""Supplement. What remains hidden if we learn both exact policy counts?"""
from collections import defaultdict
from functools import cache
from itertools import product
import json

N = 4
PANELS = tuple(product((0, 1), repeat=N))


def edits(world):
    x, c = world
    return tuple(a-b for a, b in zip(x, c))


def switches(world):
    return sum(abs(e) for e in edits(world))


@cache
def cost(worlds, target):
    """A check reveals both actions on one named case."""
    if len({target(w) for w in worlds}) == 1:
        return 0
    best = N + 1
    for i in range(N):
        cells = defaultdict(list)
        for x, c in worlds:
            cells[x[i], c[i]].append((x, c))
        if len(cells) > 1:
            best = min(best, 1 + max(cost(tuple(v), target) for v in cells.values()))
    assert best <= N
    return best


def run():
    out = []
    for a, b in product(range(N+1), repeat=2):
        worlds = tuple((x, c) for x in PANELS for c in PANELS if sum(x) == a and sum(c) == b)
        possible = sorted({switches(w) for w in worlds})
        assert possible == list(range(abs(a-b), min(a+b, 2*N-a-b)+1, 2))
        out.append(dict(exposed=a, control=b, worlds=len(worlds), switches=possible,
                        count_checks=cost(worlds, switches), edit_checks=cost(worlds, edits)))
    return out


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))

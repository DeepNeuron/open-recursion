"""Exploratory cross-check of observation-dependent codebook reuse."""
from collections import Counter
from itertools import product
import json

from census import pack, refine


def valid(table, view, memory):
    # Construct a decoder + update table directly, without refinement.
    seen = {}
    for i, row in enumerate(table):
        key = (view[i], memory[i])
        values = tuple((y, view[j], memory[j]) for y, j in row)
        if seen.setdefault(key, values) != values:
            return False
    return True


def sweep():
    counts = Counter()
    # Label permutations preserve validity. These are the five partitions of three.
    codes = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2))
    for flat in product(tuple(product(range(2), range(3))), repeat=6):
        table = (flat[:2], flat[2:4], flat[4:])
        for view in product(range(2), repeat=3):
            ids = refine(table, view)[-1]
            code = pack(view, ids)
            smallest = next(c for c in codes if valid(table, view, c))
            if not valid(table, view, code) or max(code) != max(smallest):
                raise AssertionError((table, view, code, smallest))
            counts[len(set(ids)), len(set(code))] += 1
    return {f'{a}->{b}': n for (a, b), n in sorted(counts.items())}


if __name__ == '__main__':
    print(json.dumps(sweep(), indent=2))

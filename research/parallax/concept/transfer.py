"""PRE-6829 supplement. Candidate selection receives no scoring labels."""
from collections import Counter
from itertools import permutations, product
import json
import sys

POINTS = list(product(range(3), repeat=2))
PERMS = list(permutations(range(3)))
CYCLIC = [tuple((i + j) % 3 for i in range(3)) for j in range(3)]
GROUPS = [[(0, 1, 2)], CYCLIC, PERMS]


def surviving_tables():
    for n in range(512):
        vector = [(n >> i) & 1 for i in range(9)]
        def invariant(group):
            return all(vector[3*a+b] == vector[3*g[a]+g[b]]
                       for g in group for a, b in POINTS)
        flags = tuple(int(vector[:2] == [0, 1] and invariant(group)) for group in GROUPS)
        yield n, flags, vector[2:]


def rows():
    frozen = list(surviving_tables())
    for n, flags, predictions in frozen:
        unequal = sum(v != (a != b) for (a, b), v in zip(POINTS[2:], predictions))
        directed = sum(v != (b == (a+1) % 3) for (a, b), v in zip(POINTS[2:], predictions))
        yield n, *flags, unequal, directed


def summary():
    data = list(rows())
    result = {}
    for col, name in enumerate(('none', 'cyclic', 'all'), 1):
        survivors = [r for r in data if r[col]]
        result[name] = dict(count=len(survivors),
                            unequal=Counter(str(r[4]) for r in survivors),
                            directed=Counter(str(r[5]) for r in survivors))
    return result


if __name__ == '__main__':
    if sys.argv[1:] == ['rows']:
        for r in rows():
            print(*r)
    else:
        print(json.dumps(summary(), indent=2, sort_keys=True))

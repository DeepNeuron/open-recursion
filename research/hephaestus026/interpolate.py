"""Second decoder. Fit ordinary quadratic regressions on exact full-rank subsets."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import lcm
from operator import mul
from random import Random


def feature(s):
    x = tuple(int(b) for b in f"{s:05b}")
    return (1, *x, *(a*b for a, b in combinations(x, 2)))


MATRIX = list(map(feature, range(32)))


def fit(ids):
    # Exact Gauss-Jordan. Convert to shared-denominator integer predictions.
    a = [list(map(Fraction, MATRIX[s] + tuple(int(i == j) for j in range(16))))
         for i, s in enumerate(ids)]
    for i in range(16):
        k = next((j for j in range(i, 16) if a[j][i]), None)
        if k is None:
            return None
        a[i], a[k] = a[k], a[i]
        a[i] = [x/a[i][i] for x in a[i]]
        for j in range(16):
            if j != i and a[j][i]:
                a[j] = [x-a[j][i]*y for x, y in zip(a[j], a[i])]
    den = lcm(*(x.denominator for row in a for x in row[16:]))
    inv = [[int(x*den) for x in row[16:]] for row in a]
    def prediction(row):
        return tuple(sum(map(mul, row, c)) for c in zip(*inv))
    return den, [(s, prediction(MATRIX[s])) for s in range(32) if s not in ids]


@lru_cache(maxsize=1)
def panels():
    # Prove coverage of the realized collection. No probability of success
    # is assumed. Every triple must be disjoint from at least one basis.
    r = Random(26)
    remaining = set(combinations(range(1, 32), 3))
    bases = []
    for _ in range(5000):
        ids = tuple(r.sample(range(1, 32), 16))
        selected = set(ids)
        covered = {p for p in remaining if selected.isdisjoint(p)}
        if not covered:
            continue
        result = fit(ids)
        if result is None:
            continue
        bases.append((ids, *result))
        remaining -= covered
        if not remaining:
            return bases
    raise AssertionError(("uncovered placements", len(remaining)))


def predict(rows):
    for ids, den, weights in panels():
        cols = list(zip(*(rows[i-1] for i in ids)))
        mistakes = 0
        candidate = None
        for s, w in weights:
            nums = tuple(sum(map(mul, w, col)) for col in cols)
            if any(v % den or v < 0 for v in nums):
                break
            row = tuple(v//den for v in nums)
            if s == 0:
                candidate = row
            elif row != tuple(rows[s-1]):
                mistakes += 1
                if mistakes > 3:
                    break
        else:
            return candidate
    raise ValueError("no fitting subset")

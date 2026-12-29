"""Exploratory worst case for every two-bit partition that preserves route."""
from fractions import Fraction
from itertools import combinations, product


def splits(n=8, slots=3, lower=1):
    if n == 0:
        yield ()
    elif slots:
        for k in range(lower, n+1):
            for tail in splits(n-k, slots-1, k):
                yield (k,) + tail


def census():
    # Each label must belong to one route. Allow asymmetric label counts.
    # The calibration family is closed under every such permutation.
    masks = [sum(1 << i for i in positions)
             for positions in combinations(range(16), 8)]
    print("route sizes | worst gross | mean gross | best gross")
    for i, j in product(splits(), repeat=2):
        sizes = i + j
        if len(sizes) > 4:
            continue
        offset, cells = 0, []
        for size in sizes:
            cells.append(((1 << size) - 1) << offset)
            offset += size
        values = [sum(abs(2*(cell & m).bit_count() - cell.bit_count())
                      for cell in cells) for m in masks]
        assert min(values) == sum(n % 2 for n in sizes)
        print(i, j, "|", min(values), "|", Fraction(sum(values), len(values)),
              "|", max(values))


if __name__ == "__main__":
    census()

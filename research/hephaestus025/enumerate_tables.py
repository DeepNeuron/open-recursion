"""Exhaustive second check by deleting letters from raw four-bit records."""
from itertools import combinations_with_replacement
from math import comb
import json

from .reader import bounds


def run():
    words = [f"{k:04b}" for k in range(16)]
    # Each projected count occupies four bits. At N <= 8 no carry is possible.
    units = [sum(1 << (4*(8*i + int(w[:i]+w[i+1:], 2))) for i in range(4))
             for w in words]
    result = []
    for n in range(9):
        groups = {}
        total = 0
        for sample in combinations_with_replacement(range(16), n):
            key = sum(units[i] for i in sample)
            count = sample.count(1)
            # Store possible counts as bits. A repeated count would be a
            # distinct table with the same projections and same target.
            prior = groups.get(key, 0)
            assert not prior & (1 << count)
            groups[key] = prior | (1 << count)
            total += 1
        assert total == comb(15+n, n)
        multiple = 0
        for key, mask in groups.items():
            if mask.bit_count() == 1:
                continue
            multiple += 1
            faces = [[(key >> (4*(8*i+j))) & 15 for j in range(8)] for i in range(4)]
            fit = bounds(faces)
            assert mask == sum(1 << j for j in range(fit["minimum"], fit["maximum"]+1))
        assert multiple == int(n == 8)
        result.append(dict(snapshots=n, tables=total, signatures=len(groups),
                           ambiguous=multiple))
    return result


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))

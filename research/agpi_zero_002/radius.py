"""Post hoc stress test, separate from the registered 152 input tables."""
import csv
import sys
from itertools import combinations

from diagnose import failed, flip, propose
from independent import law, mutate
from score import GOLD


def measurement(errors):
    # Two independent encodings of every trial, including tie breaking.
    t = GOLD
    for k in errors:
        t = flip(t, k)
    before = law(t)
    winners = [None, None]
    best = [before.bit_count()] * 2
    for j in range(32):
        mask = law(mutate(t, j))
        for arm in (0, 1):
            if arm and before & ~mask:
                continue
            if mask.bit_count() > best[arm]:
                best[arm] = mask.bit_count()
                winners[arm] = j
    if tuple(winners) != propose(t):
        raise ValueError(f"policy disagreement at {errors}")
    if len(errors) == 1:
        perfect = [j for j in range(32) if not failed(flip(t, j))]
        if perfect != list(errors):
            raise ValueError(f"non-unique return at {errors}")
    return [*errors, *([""] if len(errors) == 1 else []), *winners]


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["error_1", "error_2", "raw_choice", "protected_choice"])
    for n in (1, 2):
        for errors in combinations(range(32), n):
            out.writerow(measurement(errors))

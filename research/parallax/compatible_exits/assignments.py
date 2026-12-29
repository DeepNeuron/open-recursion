"""Solve named assignments directly, with no cover or graph solver."""
from collections import Counter
from itertools import combinations, permutations
import json
import sys


def assignable(options, portable):
    pending = [i for i in range(len(options)) if not (portable >> i) & 1]
    seats = sorted(set().union(*options))
    for assignment in permutations(seats, len(pending)):
        if all(place in options[person] for person, place
               in zip(pending, assignment, strict=True)):
            return True
    return False


def world(n, pair=None):
    options = [{i} for i in range(n)]
    if pair is not None:
        a, b = pair
        options[b] = {a}
    return [assignable(options, mask) for mask in range(1 << n)]


def least(row):
    return min(i.bit_count() for i, ok in enumerate(row) if ok)


def replay(emit=None):
    counts = Counter()
    for n in range(2, 6):
        normal = world(n)
        losses = [world(n, pair) for pair in combinations(range(n), 2)]
        for graph in range(1 << len(losses)):
            cases = [normal] + [row for j, row in enumerate(losses) if graph >> j & 1]
            robust = [all(bits) for bits in zip(*cases, strict=True)]
            fixed = least(robust)
            informed = max(map(least, cases))
            counts["families"] += 1
            counts["strict_gap"] += fixed > informed
            counts["max_gap"] = max(counts["max_gap"], fixed - informed)
            for mask, ok in enumerate(robust):
                counts["subsets"] += 1
                counts["safe"] += ok
                if emit:
                    emit(f"S,{n},{graph},{mask},{int(ok)}")
            if emit:
                emit(f"M,{n},{graph},{fixed},{informed}")
    return dict(counts)


if __name__ == "__main__":
    if sys.argv[1:] == ["rows"]:
        replay(print)
    else:
        print(json.dumps(replay(), sort_keys=True, indent=2))

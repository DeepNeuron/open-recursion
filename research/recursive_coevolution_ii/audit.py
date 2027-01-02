"""Exact synthetic checks for PRE-9682. Row-major order, columns -1 and +1."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product


STANDARDS = range(3)
BITS = (0, 1)
CYCLE = tuple((x + d) % 3 for x in STANDARDS for d in (-1, 1))


def structural(table):
    """Minimize the colors before the signal, and rank predecessors after it."""
    outputs = [set(table[i:i+2]) for i in (0, 2, 4)]
    edges = sum(bool(a & b) for a, b in combinations(outputs, 2))
    # A graph on three vertices needs three colors only for a triangle.
    before = 1 if edges == 0 else 3 if edges == 3 else 2
    after = max(sum(y in row for row in outputs) for y in STANDARDS)
    return before, after


def brute(table, early):
    """Try all record alphabets until one yields a single-valued decoder."""
    for size in (1, 2, 3):
        for code in product(range(size), repeat=3 if early else 6):
            decoder = {}
            for i, output in enumerate(table):
                old = i // 2
                view = output, code[old if early else i]
                if decoder.setdefault(view, old) != old:
                    break
            else:
                return size
    raise AssertionError("saving the old standard always suffices")


def census():
    counts, sizes = Counter(), Counter()
    for table in product(STANDARDS, repeat=6):
        cost = structural(table)
        sizes[str(cost)] += 1
        counts["decoder_mismatches"] += int(cost != (brute(table, True), brute(table, False)))
        counts["strict_gap"] += int(cost[0] > cost[1])
        influence = all(table[i] != table[i + 1] for i in (0, 2, 4))
        changed = all(y != i // 2 for i, y in enumerate(table))
        invertible = all(len(set(table[b::2])) == 3 for b in BITS)
        counts["tables"] += 1
        counts["influence_everywhere"] += influence
        counts["always_changes"] += changed
        counts["invertible_columns"] += invertible
        counts["combined"] += influence and changed and invertible
    counts["ordered_pairs_combined"] = counts["combined"] ** 2
    return dict(counts, sizes=dict(sizes))


def turn(x, bit):
    return CYCLE[2 * x + bit]


def apply(pair, signals, labels, votes):
    """Each signal is indexed by its recipient and chosen by the other side."""
    if not all(votes) or any(x == label for x, label in zip(pair, labels, strict=True)):
        return pair
    return tuple(turn(x, b) for x, b in zip(pair, signals, strict=True))


def bilateral():
    counts = Counter()
    for pair, signals, labels, votes in product(
        product(STANDARDS, repeat=2), product(BITS, repeat=2),
        product(STANDARDS, repeat=2), product(BITS, repeat=2)
    ):
        a, b = pair
        u, v = signals
        result = apply(pair, signals, labels, votes)
        candidate = ((a + 2 - u) % 3, (b + 2 - v) % 3)
        pre = all(votes) and a != labels[0] and b != labels[1]
        post = all(votes) and candidate[0] != labels[0] and candidate[1] != labels[1]
        counts["profiles"] += 1
        counts["post_only"] += post and not pre
        counts["pre_only"] += pre and not post
        counts["accepted"] += pre
        counts["veto_errors"] += not pre and result != pair
        if not pre:
            continue
        counts["transition_errors"] += result != candidate
        counts["unchanged_errors"] += a == result[0] or b == result[1]
        # Exercise all four independent choices of keep or restore.
        for left, right in product(BITS, repeat=2):
            x = turn(result[0], 1 - u) if left else result[0]
            y = turn(result[1], 1 - v) if right else result[1]
            counts["exit_choices"] += 1
            counts["exit_errors"] += (x, y) != (a if left else candidate[0],
                                                b if right else candidate[1])
    return dict(counts)


def histories(n):
    """Compute the exact ambiguity at each endpoint by forward path generation."""
    past = defaultdict(set)
    origins = defaultdict(set)
    errors = 0
    for start, bits in product(STANDARDS, product(BITS, repeat=n)):
        path = [start]
        for bit in bits:
            path.append(turn(path[-1], bit))
        end = path[-1]
        past[end].add(tuple(path[:-1]))
        origins[end].add(start)
        replay = [end]
        for bit in reversed(bits):
            replay.append(turn(replay[-1], 1 - bit))
        errors += path != replay[::-1]
    return {
        "depth": n,
        "origin_sizes": [len(origins[x]) for x in STANDARDS],
        "history_sizes": [len(past[x]) for x in STANDARDS],
        "replay_errors": errors,
    }


def report():
    return {"tables": census(), "cycle": bilateral(), "paths": [histories(i) for i in range(11)]}


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))

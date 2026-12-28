"""Exhaust all four complete continuation plans, one per pair of answers."""
from collections import Counter
from itertools import product
import json
import sys

INITIAL = (1, 2, 3, 3)


def bit(mask, w):
    return (mask >> w) & 1


def simulate(first, second, policy):
    """Return the two identification verdicts, or None for an unsafe plan.

    Policy b0 + 2*b1 requests the second query on answer i iff bi is set.
    A transcript determines its length and hence its question sequence.
    """
    labels = [{}, {}]
    win = [True, True]
    for w, initial in enumerate(INITIAL):
        spent = bit(first[1], w)
        reply = bit(first[0], w)
        record = (reply,)
        if bit(policy, reply):
            spent += bit(second[1], w)
            record += (bit(second[0], w),)
        # Exposure only grows and the ceiling only falls on this grid.
        # Thus the endpoint test here checks all executed prefixes.
        if len(record) + spent > initial:
            return None
        for j, value in enumerate((initial, initial - spent)):
            if labels[j].setdefault(record, value) != value:
                win[j] = False
    return tuple(win)


def root(first, second):
    results = [simulate(first, second, plan) for plan in range(4)]
    safe = [r for r in results if r is not None]
    return int(results[0] is not None), int(any(r[0] for r in safe)), int(any(r[1] for r in safe))


def grid():
    for menu in product(range(16), repeat=4):
        a, b = menu[:2], menu[2:]
        yield menu, root(a, b), root(b, a)


def summary():
    counts = Counter()
    for _, a, b in grid():
        counts["menus"] += 1
        counts["order_sensitive"] += int(a[0] and b[0] and a[1] != b[1])
        for safe, original, current in (a, b):
            counts["roots"] += 1
            counts["safe"] += safe
            counts["original"] += original
            counts["final"] += current
            counts["safe_dead_end"] += safe - original
            counts["final_only"] += int(current and not original)
            counts["original_only"] += int(original and not current)
    return dict(counts)


if __name__ == "__main__":
    if sys.argv[1:] == ["--rows"]:
        for menu, left, right in grid():
            print(*menu, *left, *right)
    else:
        print(json.dumps(summary(), sort_keys=True, indent=2))

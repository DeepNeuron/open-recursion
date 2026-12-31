"""Select at most three marks before any task labels are available."""

import argparse
from itertools import combinations

from enumerate_tasks import MARKS, cells


def price(marks, minority, erasures):
    # Keep the cost of the full original subset even after an erasure.
    canonical = []
    for removed in range(min(erasures, len(marks)) + 1):
        for left in combinations(marks, len(marks) - removed):
            sizes = sorted(c.bit_count() for c in cells(left))
            saved = max(0, minority - sum(n // 2 for n in sizes))
            canonical.append((2 * saved - len(marks), left, sizes))
    return min(canonical)


def choose(available, minority, erasures):
    offers = {}
    for size in range(4):
        for marks in combinations(available, size):
            offers[marks] = price(marks, minority, erasures)
    best = max(item[0] for item in offers.values())
    return [(marks, *item) for marks, item in offers.items() if item[0] == best]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("marks", type=int, nargs="+", choices=MARKS)
    parser.add_argument("--minority", type=int, choices=range(5), default=4)
    parser.add_argument("--loss", type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    if len(set(args.marks)) != len(args.marks):
        parser.error("Use distinct marks")
    choices = choose(sorted(args.marks), args.minority, args.loss)
    print("Retain | Guaranteed net | Worst surviving subset | Its cell sizes")
    for record, score, survivors, groups in choices:
        print(record, score, survivors, groups, sep=" | ")

"""Inspect support for one synthetic archive, including each surviving load."""

import argparse
from itertools import combinations

from census import PEERS, TARGETS, distances, label, rows


def source(digit):
    return "ABC"[(digit - 1) // 2]


def below(p, q):
    return p[0] <= q[0] and p[1] <= q[1]


def inspect(archive, budget):
    # Enumerate deletions directly. Keep one concrete anchor for each forced row.
    for size in range(budget + 1):
        for dropped in combinations("ABC", size):
            codes = [0 if d and source(d) in dropped else d for d in archive]
            survivors = [(p, d) for p, d in zip(PEERS, codes[:4]) if d % 2]
            failures = [(p, d) for p, d in zip(PEERS, codes[:4]) if d and not d % 2]
            if any(below(p, q) for p, _ in failures for q, _ in survivors):
                continue
            for i, x in enumerate(TARGETS):
                if any(d and (d-1) % 2 != i for d in codes[4:]):
                    continue
                for p, d in failures:
                    if below(p, x):
                        yield dropped, x, "prevented", (source(d), p)
                        break
                else:
                    for q, d in survivors:
                        if below(x, q):
                            yield dropped, x, "safe_anyway", (source(d), q)
                            break
                    else:
                        yield dropped, x, "ambiguous", None


def intact_losses():
    """Post-registration subset with a coherent archive before any deletion."""
    counts = {"prevented": 0, "safe_anyway": 0}
    for _, costs in rows():
        outcome = label(costs, 1)
        if min(costs[:2]) == 0 and outcome in counts and label(costs[2:], 1) == "ambiguous":
            counts[outcome] += 1
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="six digits, each from 0 to 6")
    parser.add_argument("budget", type=int, choices=range(4))
    args = parser.parse_args()
    if len(args.archive) != 6 or set(args.archive) - set("0123456"):
        parser.error("expected exactly six digits from 0 to 6")
    archive = tuple(map(int, args.archive))
    costs = distances(archive)
    print("Joint", label(costs, args.budget), "| Split", label(costs[2:], args.budget))
    print("Dropped | Load | Joint outcome | Witness (source, load)")
    for deleted, point, verdict, witness in inspect(archive, args.budget):
        print("".join(deleted) or "-", point, verdict, witness or "-", sep=" | ")

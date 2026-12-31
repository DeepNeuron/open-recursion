"""Supplementary cohort stress test. Keep the same suspect archives for everyone."""
from itertools import combinations, product
import json

BALLOTS = tuple(product('XY', repeat=3))
REPORTS = tuple(product('XY-', repeat=3))
SURVIVORS = tuple(tuple(combinations(range(3), 3-k)) for k in range(3))


def direct(reports):
    costs = []
    for b in BALLOTS:
        cost = sum(any(x != '-' and x != y for x, y in zip(r, b)) for r in reports)
        costs.append((b, cost))
    return costs


def interval_union(reports, k):
    counts = set()
    # Exactly k removals suffice. Any smaller deletion can be extended
    # without eliminating a ballot. More remaining evidence only constrains.
    for kept in SURVIVORS[k]:
        columns = [{reports[g][i] for g in kept} - {'-'} for i in range(3)]
        if any(len(col) == 2 for col in columns):
            continue
        lo = sum('X' in col for col in columns)
        hi = 3 - sum('Y' in col for col in columns)
        counts.update(range(lo, hi+1))
    return counts


def summary():
    rows = [dict(nonempty=0, gaps=0, majority_known=0,
                 majority_no_named_vote=0, count_no_named_vote=0) for _ in range(3)]
    for reports in product(REPORTS, repeat=3):
        costs = direct(reports)
        for k, row in enumerate(rows):
            options = [b for b, c in costs if c <= k]
            counts = {b.count('X') for b in options}
            if counts != interval_union(reports, k):
                raise AssertionError((reports, k))
            if not options:
                continue
            row['nonempty'] += 1
            row['gaps'] += max(counts)-min(counts)+1 > len(counts)
            majority = len({n >= 2 for n in counts}) == 1
            unnamed = all(len(set(col)) == 2 for col in zip(*options))
            row['majority_known'] += majority
            row['majority_no_named_vote'] += majority and unnamed
            row['count_no_named_vote'] += len(counts) == 1 and unnamed
    return rows


if __name__ == '__main__':
    print(json.dumps(summary(), indent=2, sort_keys=True))

"""PRE-6918. Deterministic, one-cut memory with a fixed policy menu."""
from collections import Counter
from itertools import combinations, product
import json

ROWS = tuple(row for row in product(range(3), repeat=3) if min(row) == 0)
POLICIES = range(3)
ASSIGNMENTS = tuple((len(set(a)), a) for a in product(POLICIES, repeat=4))


def by_menu(table):
    """Use exactly k columns. Adding columns cannot worsen any row."""
    out = []
    for k in (1, 2, 3):
        pairs = []
        for menu in combinations(POLICIES, k):
            loss = [min(row[p] for p in menu) for row in table]
            pairs.append((sum(loss), max(loss)))
        total, conditional = min(pairs)
        out.append((total, min(peak for _, peak in pairs), conditional))
    return tuple(out)


def by_assignment(table):
    """Enumerate all 81 full-history policies, charging distinct outputs."""
    sums = [9] * 4
    peaks = [3] * 4
    tied = [3] * 4
    a, b, c, d = table
    for k, (i, j, l, m) in ASSIGNMENTS:
        losses = a[i], b[j], c[l], d[m]
        cost, worst = sum(losses), max(losses)
        if cost < sums[k]:
            sums[k], tied[k] = cost, worst
        elif cost == sums[k] and worst < tied[k]:
            tied[k] = worst
        if worst < peaks[k]:
            peaks[k] = worst
    for k in (2, 3):
        sums[k], tied[k] = min((sums[k-1], tied[k-1]), (sums[k], tied[k]))
        peaks[k] = min(peaks[k-1], peaks[k])
    return tuple(zip(sums[1:], peaks[1:], tied[1:], strict=True))


def pairwise(table):
    return all(any(x == y == 0 for x, y in zip(u, v, strict=True))
               for u, v in combinations(table, 2))


def run():
    histogram = [Counter() for _ in POLICIES]
    zero = [0] * 3
    conflicts = [0] * 3
    examples, errors = {}, []
    traps = 0
    for table in product(ROWS, repeat=4):
        x = by_menu(table)
        y = by_assignment(table)
        if x != y:
            errors.append(dict(table=table, menu=x, assignments=y))
        zero[next(i for i, (s, _, _) in enumerate(x) if s == 0)] += 1
        if x[0][0] and pairwise(table):
            traps += 1
            examples.setdefault("pairwise", table)
        for i, (total, peak, tied) in enumerate(x):
            histogram[i][f"{total},{peak},{tied}"] += 1
            if peak < 2 == tied:
                conflicts[i] += 1
                examples.setdefault(f"strict_{i+1}", table)
    return dict(tables=sum(zero), zero_labels=zero, pairwise_traps=traps,
                strict_conflicts=conflicts, histogram=histogram,
                first_examples=examples, errors=errors)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))

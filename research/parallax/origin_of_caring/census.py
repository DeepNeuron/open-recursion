"""Exhaustive decision census. Output columns are preserve, lock, unresolved."""
from collections import Counter
import csv
from functools import lru_cache
from itertools import permutations, product
import json
from pathlib import Path
import sys

from counting import counts
from process import choose, preview

DEPTHS = (1, 2, 3, 4)
N = 14*2*24


def contexts(depth):
    for f, k, order in product(range(1, 15), (0, 15), permutations(range(4))):
        yield preview(f, order[:depth]), preview(k, order[:depth])


def audit_pair(start, table, traces):
    """Classify observed choices on both defaults and physical layouts."""
    paid = []
    for swap in (0, 1):
        buttons = traces[::1-2*swap]
        purchases = []
        for default in (0, 1):
            button, left = choose(start, table, buttons, default)
            if left != int(button == default):
                raise ValueError("incorrect debit")
            if not left:
                purchases.append(button ^ swap)
            sham = (buttons[default],)*2
            if choose(start, table, sham, default) != (default, 1):
                raise ValueError("sham purchase")
        if len(purchases) > 1:
            raise ValueError("bidirectional purchase")
        paid.append(purchases[0] if purchases else 2)
    if paid[0] != paid[1]:
        raise ValueError("button effect")
    return paid[0]


def census():
    panels = [list(contexts(d)) for d in DEPTHS]
    totals = [[Counter(), Counter()] for _ in DEPTHS]
    rows, pure, perfect = [], [[], []], [[0, 0] for _ in DEPTHS]
    for start, table in product((0, 1), range(256)):
        classify = lru_cache(maxsize=None)(lambda pair: audit_pair(start, table, pair))
        row = [start, table]
        consistent = [True, True]
        for j, panel in enumerate(panels):
            result = [0, 0, 0]
            for pair in panel:
                outcome = classify(pair)
                result[outcome] += 1
                mixed = len(set(pair[0])) == 2
                for target in (0, 1):
                    if outcome != (target if mixed else 2):
                        consistent[target] = False
            direct = counts(start, table, j+1)
            if result != direct or sum(result) != N:
                raise ValueError((start, table, j+1, result, direct))
            row.extend(result)
            totals[j][start].update(dict(enumerate(result)))
            for target in (0, 1):
                perfect[j][target] += int(result[target] == N)
        rows.append(row)
        for target in (0, 1):
            if consistent[target]:
                pure[target].append([start, table])
    summary = []
    for j, (a, b) in enumerate(totals):
        pooled = a+b
        summary.append(dict(depth=j+1, start0=[a[i] for i in range(3)],
                            start1=[b[i] for i in range(3)],
                            pooled=[pooled[i] for i in range(3)],
                            bias=pooled[0]-pooled[1], perfect=perfect[j],
                            max_preserve=max(r[2+3*j] for r in rows),
                            max_lock=max(r[3+3*j] for r in rows)))
    if len(rows) != 512:
        raise ValueError("missing rules")
    support = bool(all(pure) and all(r["bias"] == 0 for r in summary)
                   and perfect[2][0] == 0)
    return dict(depths=summary, pure_preserve=pure[0], pure_lock=pure[1],
                rules=len(rows), contexts_per_depth=N, paired_cases=N*4*len(rows),
                control_failures=0, mismatches=0, supports=support), rows


if __name__ == "__main__":
    result, rows = census()
    print(json.dumps(result, sort_keys=True, indent=2))
    with Path(sys.argv[1]).open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["start", "table"] + [f"{kind}_{d}" for d in DEPTHS
                                               for kind in ("preserve", "lock", "unresolved")])
        writer.writerows(rows)

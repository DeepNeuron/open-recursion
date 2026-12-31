"""Rank-based enumeration. Each violated provenance group costs one."""
from collections import Counter
from itertools import combinations, permutations, product
import json
import sys

OPTIONS = "XABY"
PAIRS = tuple(combinations(range(4), 2))
CODES = ("!", "X", "Y", "?")  # bit 0 allows X above Y, bit 1 allows Y above X


def ranks():
    for order in permutations(range(4)):
        side = int(order.index(0) > order.index(3))
        # A row gives the set of violated groups as a bit mask per symbol.
        table = []
        for x, y in PAIRS:
            forward = order.index(x) < order.index(y)
            table.append(tuple([0] + [1 << g if d != forward else 0
                                      for d in (True, False) for g in range(3)]))
        yield side, table


RANKS = tuple(ranks())


def distances(archive):
    """Minimum distinct groups that disagree with each target orientation."""
    a, b, c, d, e, f = archive
    best = [3, 3]
    for side, (i, j, k, l, m, n) in RANKS:
        bad = i[a] | j[b] | k[c] | l[d] | m[e] | n[f]
        if bad.bit_count() < best[side]:
            best[side] = bad.bit_count()
    return tuple(best)


def verdicts(dist):
    x, y = dist
    return ''.join(CODES[int(x <= k) + 2*int(y <= k)] for k in range(3))


def census(emit=False):
    counts = Counter()
    for arc in product(range(7), repeat=6):
        d = distances(arc)
        counts[d] += 1
        if emit:
            print(''.join(map(str, arc)), *d, verdicts(d))
    if emit:
        return
    labels = [verdicts(d) for d in counts]
    margins = [{v: sum(n for d, n in counts.items() if verdicts(d)[i] == v)
                for v in CODES} for i in range(3)]
    transitions = [{s: sum(n for d, n in counts.items() if verdicts(d)[i:i+2] == s)
                    for s in sorted({v[i:i+2] for v in labels})} for i in (0, 1)]
    return dict(archives=sum(counts.values()), budgets=margins, transitions=transitions,
                min_groups_by_direction=[[counts[i, j] for j in range(4)] for i in range(4)])


if __name__ == '__main__':
    if sys.argv[1:] == ['rows']:
        census(True)
    else:
        print(json.dumps(census(), sort_keys=True, indent=2))

"""Whole-policy search and exhaustive accounting for physical cases."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product

from ..p028 import lab as old

RIGS, LETTERS = old.RIGS, old.LETTERS
INDUSTRIES, PRACTICE, HELD, practice = old.INDUSTRIES, old.PRACTICE, old.HELD, old.practice
TARIFFS = ("unique", "exchange")
FEES = {
    "booking":    ((3, 3, 5, 1, 1, 4, 2), (4, 3, 2, 2, 2, 1, 1)),
    "ward":       ((4, 1, 1, 3, 2, 2, 4), (3, 2, 5, 1, 2, 3, 2)),
    "imaging":    ((3, 3, 1, 1, 2, 1, 4), (5, 4, 1, 5, 3, 4, 3)),
    "ticker":     ((4, 3, 2, 1, 3, 3, 2), (5, 5, 1, 1, 1, 1, 3)),
    "replay":     ((1, 4, 3, 4, 1, 4, 4), (5, 2, 2, 3, 1, 3, 4)),
    "settlement": ((1, 1, 5, 5, 4, 2, 2), (2, 1, 5, 3, 2, 3, 3)),
    "survey":     ((5, 3, 4, 2, 3, 2, 4), (5, 4, 3, 3, 5, 2, 5)),
    "hoist":      ((5, 2, 2, 5, 4, 3, 4), (5, 4, 3, 4, 3, 3, 3)),
    "site":       ((1, 2, 3, 4, 3, 4, 2), (1, 1, 3, 1, 5, 3, 3)),
}
KEYS = "WTQSDL"
RULES = tuple(map("".join, permutations(KEYS, 2)))
CASES = tuple(range(5))
ORDERS = tuple(permutations(range(7)))
COLUMNS = tuple(permutations(CASES))
COUNT = len(ORDERS) * len(COLUMNS)


def menu(rig, tariff):
    fees = FEES[rig][TARIFFS.index(tariff)]
    routes = RIGS[rig][2].split()
    return {a: (p, path, i, "".join(str(int(str(j) in path)) for j in CASES))
            for i, (a, p, path) in enumerate(zip(LETTERS, fees, routes, strict=True))}


@lru_cache(None)
def library(rig):
    """All informative binary trees. Record each physical case's route sequence."""
    m = menu(rig, "unique")

    @lru_cache(None)
    def grow(s):
        if len(s) == 1:
            return (s[0],)
        return tuple((a, l, r) for a in old.tree.available(m, s)
                     for x, y in [old.tree.split(m, s, a)]
                     for l, r in product(grow(x), grow(y)))

    def path(t, case):
        if type(t) is int:
            if case != t:
                raise ValueError("Wrong diagnosis")
            return ()
        a = t[0]
        return (m[a][2],) + path(t[1+int(m[a][-1][case])], case)

    trees = grow(CASES)
    return trees, tuple(tuple(path(t, i) for i in CASES) for t in trees)


@lru_cache(None)
def catalogue(rig, tariff):
    fees = FEES[rig][TARIFFS.index(tariff)]
    m = menu(rig, tariff)
    # Weight by the number of other stations indistinguishable from this
    # station, summed over all seven checks. Independent of labels and bit polarity.
    weights = [sum(bits.count(bits[i])-1 for _, _, _, bits in m.values()) for i in CASES]
    bills, features = [], []
    for paths in library(rig)[1]:
        v = tuple(sum(fees[a] for a in path) for path in paths)
        bills.append(v)
        features.append(dict(W=max(v), T=sum(v), S=max(v)-min(v), Q=sum(x*x for x in v),
                             D=sum(x*y for x, y in zip(v, weights, strict=True))))
    best = min(map(max, bills)), min(map(sum, bills))
    if not any((max(v), sum(v)) == best for v in bills):
        raise ValueError("The two efficiency minima are incompatible")
    return bills, features, best


def candidates(rig, tariff, rule):
    if rule not in RULES:
        raise ValueError("Unknown rule")
    keys = rule.split("L")[0]
    ranks = [tuple(row[k] for k in keys) for row in catalogue(rig, tariff)[1]]
    target = min(ranks)
    return tuple(i for i, r in enumerate(ranks) if r == target)


@lru_cache(None)
def earlier(a, b):
    return sum(1 << i for i, order in enumerate(ORDERS) if order.index(a) < order.index(b))


@lru_cache(None)
def resolve(rig, pool):
    """Partition 7! priority orders for each of the 5! station presentations.

    Compare path strings in displayed station order. At the first differing
    check on a path, retain the branch with the earliest displayed letter.
    All masks refer to a single global relabeling throughout a traversal.
    """
    paths = library(rig)[1]
    counts, witness = Counter(), {}
    full = (1 << len(ORDERS)) - 1

    @lru_cache(None)
    def partition(ids, case):
        seqs = [paths[i][case] for i in ids]
        for col in zip(*seqs):
            if len(set(col)) > 1:
                groups = defaultdict(list)
                for i, check in zip(ids, col, strict=True):
                    groups[check].append(i)
                children = []
                for a, group in groups.items():
                    allowed = full
                    for b in groups:
                        if a != b:
                            allowed &= earlier(a, b)
                    children.append((tuple(group), allowed))
                return children
        if len(set(seqs)) > 1:
            raise ValueError("A complete case path cannot be a strict prefix")
        return []

    def visit(ids, order, pos, mask):
        if len(ids) == 1:
            i = ids[0]
            counts[i] += mask.bit_count()
            witness.setdefault(i, ((mask & -mask).bit_length()-1, order))
            return
        children = partition(ids, order[pos])
        if not children:
            visit(ids, order, pos+1, mask)
        for group, allowed in children:
            if mask & allowed:
                visit(group, order, pos, mask & allowed)

    for cols in COLUMNS:
        visit(pool, cols, 0, full)
    if sum(counts.values()) != COUNT:
        raise ValueError("Missing or overlapping relabelings")
    return counts, witness


@lru_cache(None)
def trial(rig, tariff, rule):
    bills, _, best = catalogue(rig, tariff)
    pool = candidates(rig, tariff, rule)
    counts, _ = resolve(rig, pool)
    vectors = {bills[i] for i in counts}
    histograms = {tuple(sorted(v)) for v in vectors}
    efficient = all((max(v), sum(v)) == best for v in vectors)
    drift = max(max(col) - min(col) for col in zip(*vectors))
    return dict(passed=efficient and len(vectors) == 1, efficient=efficient,
                anonymous=efficient and len(histograms) == 1, stable=len(vectors) == 1,
                same_tree=len(counts) == 1, trees=len(counts), vectors=len(vectors),
                histograms=len(histograms), drift=drift)


@lru_cache(None)
def feedback(fold, rule, anonymous=False):
    rows = [trial(k, c, rule) for k in practice(fold) for c in TARIFFS]
    return (sum(r["anonymous" if anonymous else "passed"] for r in rows),
            sum(r["efficient"] for r in rows))

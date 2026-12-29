"""Finite hypothetical choices. All prices and world probabilities are exact."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
import json

AXES = "PCOG"
PLANS = "ABCD"
TABLES = ((0, 0, 0, 0), (12, 12, 12, 12), (3, 5, 10, 15), (6, 9, 8, 6))
PAIRS = tuple(combinations(range(4), 2))
MIXES = tuple(w for w in product(range(7), repeat=4) if sum(w) == 6)
BITS = "pblr"
WORLDS = tuple(product((0, 1), repeat=4))


def features(i, tables):
    distinct = set(tables)
    old = {0, 15, 3, 12, 5, 10}
    return (4*int(i == 0), 4-(tables[0] ^ 12).bit_count(),
            len(distinct), len(distinct - old))


ROWS = tuple(features(i, t) for i, t in enumerate(TABLES))


def scores(w, rows=ROWS):
    return tuple(sum(x*y for x, y in zip(w, row, strict=True)) for row in rows)


def winners(values):
    return "".join(k for k, v in zip(PLANS, values, strict=True) if v == max(values))


def sweep(left, right):
    # The response string runs from a 24-unit toll on the right to 24 on the left.
    def response(t):
        a, b = left-max(t, 0), right-max(-t, 0)
        return "L" if a > b else "R" if b > a else "="
    return "".join(response(t) for t in range(-24, 25))


def identify(rows=ROWS):
    free, observed = Counter(), []
    for w in MIXES:
        values = scores(w, rows)
        free[winners(values)] += 1
        observed.append(tuple(sweep(values[i], values[j]) for i, j in PAIRS))
    by_subset = {}
    for n in range(7):
        for subset in combinations(range(6), n):
            label = " ".join(PLANS[PAIRS[k][0]]+PLANS[PAIRS[k][1]] for k in subset)
            by_subset[label or "none"] = len({tuple(row[k] for k in subset) for row in observed})
    full = [k for k, v in by_subset.items() if v == len(MIXES)]
    size = min((len(k.split()) for k in full), default=None)
    return dict(free=dict(sorted(free.items())), classes=len(set(observed)),
                free_ties=sum(n for k, n in free.items() if len(k) > 1),
                priced_ties=sum(s.count("=") for row in observed for s in row),
                minimum=[k for k in full if len(k.split()) == size],
                subset_classes=by_subset)


def histories():
    states, signatures = {}, set()
    for order in permutations(AXES):
        end = order[-1]
        w = tuple(1+2*(k == end) for k in AXES)
        v = scores(w)
        signature = tuple(sweep(v[i], v[j]) for i, j in PAIRS)
        signatures.add(signature)
        states.setdefault(end, dict(weights=w, scores=v, free=winners(v), orders=[]))
        states[end]["orders"].append("".join(order))
    return dict(terminal=states, classes=len(signatures))


def benefit(world, motive):
    power, billing, local, replacement = world
    return 4*power*billing*local*(1 if motive == "P" else 1-replacement)


def decision(world, visible, motive):
    cell = [other for other in WORLDS
            if all(world[k] == other[k] for k in visible)]
    return sum(benefit(x, motive) for x in cell) > len(cell)


def probe(motive, visible):
    errors = regret = buys = misses = 0
    for world in WORLDS:
        buy = decision(world, visible, motive)
        gain = benefit(world, motive)-1
        buys += buy
        errors += buy != (gain > 0)
        misses += (not buy) and gain > 0
        regret += max(gain, 0)-buy*gain
    return dict(buys=buys, errors=errors, missed=misses, regret=str(Fraction(regret, 16)))


def continuity():
    rows = {}
    for n in range(5):
        for visible in combinations(range(4), n):
            key = "".join(BITS[i] for i in visible) or "none"
            rows[key] = {m: probe(m, visible) for m in "PC"}
    return rows


def contrast():
    diff = Counter()
    for w in WORLDS:
        r = "successful" if w[3] else "failed"
        diff[r] += decision(w, range(4), "P") != decision(w, range(4), "C")
    return dict(diff)


def run():
    return dict(features=ROWS, mixtures=len(MIXES), prices=identify(), histories=histories(),
                continuity=continuity(), disagreements=contrast())


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

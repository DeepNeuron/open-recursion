"""Direct assignment search and conflict splitting for PRE-6808. Stdlib only."""
import itertools as it
import json
import sys
from collections import Counter

CASES = range(4)
ACTIONS = range(3)
CUTS = range(1, 8)  # representatives omit case 3
PARTITIONS = [p for p in it.product(range(4), repeat=4)
              if all(x <= 1 + max(p[:i], default=-1) for i, x in enumerate(p))]
ASSIGNMENTS = list(it.product(ACTIONS, repeat=4))


def members(mask):
    return [i for i in CASES if mask >> i & 1]


def width(p, assignment):
    return max(len({assignment[i] for i in CASES if p[i] == label})
               for label in set(p))


WIDTHS = [[width(p, assignment) for assignment in ASSIGNMENTS] for p in PARTITIONS]


def errors(menus):
    wrong = [sum(not (m >> a & 1) for m, a in zip(menus, assignment))
             for assignment in ASSIGNMENTS]
    for widths in WIDTHS:
        best = [4, 4, 4]
        for w, cost in zip(widths, wrong):
            best[w - 1] = min(best[w - 1], cost)
        best[1] = min(best[:2])
        best[2] = min(best)
        yield best


def conflicts(menus):
    """Retain only minimal subsets whose menus have empty intersection."""
    minimal = []
    for group in range(1, 16):
        if any(group & s == s for s in minimal):
            continue
        if not any(all(menus[i] >> a & 1 for i in members(group)) for a in ACTIONS):
            minimal.append(group)
    return minimal


def answers(minimal):
    # Bit q-1 selects the q-th cut. Minimize over all sublibraries.
    splitters = [sum(1 << (q - 1) for q in CUTS if 0 < (q & s) < s) for s in minimal]
    works = [qs for qs in range(128) if all(qs & opts for opts in splitters)]
    return [min((qs.bit_count() for qs in works if qs & lib == qs), default=8)
            for lib in range(128)]


def run(emit=False):
    hist = [Counter(), Counter()]
    changes = pairs = 0
    sizes = Counter()
    for menus in it.product(range(1, 8), repeat=4):
        out = []
        for best in errors(menus):
            ks = [next(i for i, e in enumerate(best, 1) if e <= t) for t in range(2)]
            for c, k in zip(hist, ks):
                c[str(k)] += 1
            changes += ks[0] != ks[1]
            out.extend(best + ks)
        minimal = conflicts(menus)
        blind = bool(minimal) and all(s.bit_count() > 2 for s in minimal)
        pairs += blind
        costs = answers(minimal)
        sizes.update('impossible' if n == 8 else str(n) for n in costs)
        if emit:
            print(''.join(map(str, (*menus, *out, int(blind), *costs))))
    return dict(capacities=hist, one_exception_changes=changes,
                question_minima=sizes, pairs_miss=pairs)


if __name__ == '__main__':
    if sys.argv[1:] == ['rows']:
        run(True)
    else:
        print(json.dumps(run(), indent=2, sort_keys=True))

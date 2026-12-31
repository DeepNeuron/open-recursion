"""Registered exhaustive search. No weights, network services or randomness."""
import json
from collections import Counter
from itertools import combinations, product

from alignment import PAIRS, act, comparisons, decode, remember, report

WORLDS = tuple(product(range(2), repeat=5))
FAULTS = [()] + [(p,) for p in PAIRS]


def histories():
    states = [set() for _ in range(3)]
    costs = [Counter() for _ in states]
    failures = [0, 0, 0]
    retained = Counter()
    for w, fault in product(WORLDS, FAULTS):
        rec = report(w, fault)
        rel = decode(rec)
        if comparisons(rel) != comparisons(w):
            raise ValueError("bad relative calibration")
        retained[rel] += 1
        for b in range(3):
            m = remember(rec, b)
            states[b].add(m)
            for pair, expected in zip(PAIRS, comparisons(w)):
                used = []

                def ask(i):
                    if i not in range(1, 5):
                        raise ValueError("unauthorized comparison")
                    used.append(i)
                    return w[0] ^ w[i]

                failures[b] += act(m, pair, ask) != expected
                costs[b][len(used)] += 1
                if len(used) > b:
                    raise ValueError("too many fresh checks")
    return [dict(states=len(states[i]), errors=failures[i], reads=dict(costs[i]))
            for i in range(3)], sorted(retained.values())


def cell_search():
    # One bit from any camera, then any unary Boolean function, including
    # both constants. Choose a different bit for each request and memory cell.
    rows = [comparisons(w) for w in WORLDS if w[0] == 0]
    columns = [sum(bit << i for i, bit in enumerate(c)) for c in zip(*rows)]
    all_rows = (1 << len(rows))-1
    allowed = [0, all_rows] + columns[:4] + [all_rows ^ c for c in columns[:4]]
    sizes = Counter()
    largest = []
    for cell in range(1, all_rows+1):
        available = {c & cell for c in allowed}
        if all((c & cell) in available for c in columns):
            sizes[cell.bit_count()] += 1
            if not largest or cell.bit_count() > largest[0].bit_count():
                largest = [cell]
            elif cell.bit_count() == largest[0].bit_count():
                largest.append(cell)
    covers = sum((a | b | c | d) == all_rows for a,b,c,d in combinations(largest, 4))
    return dict(sizes=dict(sizes), max_cells=sorted(largest), four_cell_covers=covers)


def deletion_search():
    # Directly project the allowed noisy reports. A collision between
    # distinct action profiles refutes a proposed raw retention set.
    cases = [(sum(v << i for i, v in enumerate(report(w, f))), comparisons(w))
             for w, f in product(WORLDS, FAULTS)]
    counts = {i: 0 for i in range(11)}
    safe = []
    for mask in range(1024):
        lookup = {}
        conflict = False
        for value, answer in cases:
            key = value & mask
            if lookup.setdefault(key, answer) != answer:
                conflict = True
        if not conflict:
            safe.append(mask)
            counts[mask.bit_count()] += 1
    return dict(counts=counts, safe_masks=safe)


def attacks():
    plain = (0, 0, 0, 0, 0)
    flipped = (1, 0, 0, 0, 0)
    a = report(plain, ((0, 3),))
    b = report(flipped, ((0, 4),))
    c = report(plain, ((0, 1), (0, 2)))
    d = report(flipped, ((0, 3), (0, 4)))
    aligned = [comparisons(w) for w in WORLDS]
    old_errors = sum(x != y for old, new in product(aligned, repeat=2)
                     for x,y in zip(old,new))
    winners = Counter()
    for w, f in product(WORLDS, FAULTS):
        r = report(w, f)
        x = decode(r)
        why = tuple(p for p, u, v in zip(PAIRS, r, comparisons(x)) if u != v)
        if why != f:
            raise ValueError("bad retrospective diagnosis")
        winners[(x, why)] += 1
    # Without historical distinctions, best constant decision per request.
    common = sum(min(col.count(0), col.count(1)) for col in zip(*aligned))*len(FAULTS)
    return dict(outcome_only_errors=common, full_current_errors=sum(
        act(remember((),2), p, lambda i: w[0]^w[i]) != truth
        for w in WORLDS for p,truth in zip(PAIRS,comparisons(w))),
        action_and_fault_profiles=len(winners), independent_reset_errors=old_errors,
        independent_reset_trials=len(WORLDS)**2*10,
        erased_01_02=[a[2:], b[2:]], double_fault=[c,d])


if __name__ == "__main__":
    codes, multiplicities = histories()
    print(json.dumps(dict(codes=codes, per_profile=multiplicities, cells=cell_search(),
                          deletion=deletion_search(), attacks=attacks()), indent=2, sort_keys=True))

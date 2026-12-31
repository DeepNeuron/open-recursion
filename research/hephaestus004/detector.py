"""Synthesize and fault-inject a self-checking, single-shot readout."""
from collections import Counter
from itertools import combinations, permutations, product
import json

from research.hephaestus003.instrument import (
    A, B, PRICE, SITES, SPLIT, bit, check, patterns, run,
)

LINES = tuple(m for m in SPLIT if m.bit_count() == 3)
SINGLE = (1, 2, 4)
DOUBLE = (3, 5, 6)


def positions(mask):
    return tuple(i for i in SITES if bit(i) & mask)


def schedule(rows, targets):
    """A target must finish all control duties before its first write."""
    blocks = [tuple((c, t) for c in positions(m) if c != t)
              for m, t in zip(rows, targets, strict=True)]
    for order in permutations(blocks):
        route = sum(order, ())
        if all(c not in {u for _, u in route[:i]}
               for i, (c, _) in enumerate(route)):
            return route
    return None


def designs():
    for rows in combinations(LINES, 3):
        for targets in product(*map(positions, rows)):
            if len(set(targets)) != 3:
                continue
            gates = schedule(rows, targets)
            if gates:
                price = 3 + len(gates) + sum(PRICE[t-1] for t in targets)
                yield price, rows, targets, gates


def votes(rows, targets, s, z):
    return sum(bool(z & bit(t)) ^ bool(m & bit(s))
               for m, t in zip(rows, targets, strict=True))


def decode(rows, targets, s, z):
    if s == 0:
        return None
    return {0: 0, 3: 1}.get(votes(rows, targets, s, z))


def events(gates, targets, extra):
    # (source error, per-gate post-flips, read error)
    for e in patterns(gates, True):
        yield 0, e, 0
    for t in targets:
        yield 0, (), bit(t)
    for d in SINGLE + extra:
        yield d, (), 0


def passes(design, extra):
    """Exact record shifts. A changed record must leave the clean set."""
    _, rows, targets, gates = design
    panel = sum(map(bit, targets))
    for d, e, r in events(gates, targets, extra):
        dz = (run(0, gates, e) ^ r) & panel
        if d or dz:
            for s in SITES:
                # One clean class suffices. The other complements all votes.
                clean = sum(bit(t) for m, t in zip(rows, targets, strict=True)
                            if m & bit(s))
                if decode(rows, targets, s ^ d, clean ^ dz) is not None:
                    return False
    return True


def audit(design, extra):
    """Directly run every shot. No assumption of linearity or class symmetry."""
    _, rows, targets, gates = design
    panel = sum(map(bit, targets))
    counts = Counter(clean=0, unchanged=0, alarm=0, missed=0, majority_wrong=0)
    for label, shots in enumerate((A, B)):
        for x in shots:
            s, z = check(x), run(x, gates) & panel
            for d, e, r in events(gates, targets, extra):
                u, w = s ^ d, (run(x, gates, e) ^ r) & panel
                answer = decode(rows, targets, u, w)
                if (u, w) == (s, z):
                    assert answer == label
                    counts['unchanged' if any(e) else 'clean'] += 1
                else:
                    counts['alarm' if answer is None else 'missed'] += 1
                if u and (votes(rows, targets, u, w) >= 2) != label:
                    counts['majority_wrong'] += 1
    return dict(counts)


def report():
    pool = list(designs())
    results = dict(triples=len(set(d[1] for d in pool)), assignments=len(pool))
    for name, extra in [('single', ()), ('extended', DOUBLE)]:
        valid = [d for d in pool if passes(d, extra)]
        best = min(valid)
        cost, rows, targets, gates = best
        results[name] = dict(triples=len(set(d[1] for d in valid)),
                             assignments=len(valid), cost=cost, rows=rows,
                             targets=targets, gates=gates, counts=audit(best, extra))
    return results


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))

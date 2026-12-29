"""Exact forecasts, reference and cheapest support in a two-copy universe."""
from collections import Counter, defaultdict
from functools import cache
from itertools import product
from fractions import Fraction
import csv
import sys

BUNDLES = tuple(range(8))
PROBES = tuple(range(1, 7))


def on(law, bundle):
    return (law >> bundle) & 1


def monotone(law):
    return all(not on(law, b) or on(law, b | bit)
               for b in BUNDLES for bit in (1, 2, 4))


LAWS = tuple(law for law in range(128, 256, 2) if monotone(law))
WORLDS = tuple(product(LAWS, LAWS, (0, 1)))


@cache
def cheapest(law):
    working = [b for b in BUNDLES if on(law, b)]
    cost = min(b.bit_count() for b in working)
    return frozenset(b for b in working if b.bit_count() == cost)


def common(laws):
    return frozenset(BUNDLES).intersection(*(cheapest(law) for law in laws))


def observations(probes, located):
    mask = sum(1 << b for b in probes)
    classes = defaultdict(list)
    for a, b, index in WORLDS:
        classes[a & mask, b & mask, index if located else None].append((a, b, index))
    return classes


def statistics(classes):
    exact_world = exact_self = exact_action = common_cells = 0
    for cell in classes.values():
        pairs = Counter((a, b) for a, b, _ in cell)
        targets = Counter((a, b)[i] for a, b, i in cell)
        exact_world += max(pairs.values())
        exact_self += max(targets.values())
        exact_action += max(sum(n for law, n in targets.items() if r in cheapest(law))
                            for r in BUNDLES)
        common_cells += bool(common(targets))
    return dict(classes=len(classes), world=exact_world, self_map=exact_self,
                best_action=exact_action, common_cells=common_cells)


def panels():
    for mask in range(64):
        probes = tuple(b for b in PROBES if mask & (1 << (b-1)))
        for located in (False, True):
            yield dict(mask=mask, probes=".".join(map(str, probes)) or "none",
                       located=int(located), **statistics(observations(probes, located)))


@cache
def solve(candidates, task):
    """Return minimax depth and a tree containing its explicit decisions."""
    if task == "map" and len(candidates) == 1:
        return 0, {"law": candidates[0]}
    if task == "act" and common(candidates):
        return 0, {"bundle": min(common(candidates))}
    choices = []
    for r in PROBES:
        no = tuple(x for x in candidates if not on(x, r))
        yes = tuple(x for x in candidates if on(x, r))
        if no and yes:
            a, left = solve(no, task)
            b, right = solve(yes, task)
            choices.append((1+max(a, b), dict(probe=r, off=left, on=right)))
    return min(choices, key=lambda v: v[0])


def full_panel():
    shared = 0
    extra = Counter()
    for a, b in product(LAWS, repeat=2):
        if a != b and common((a, b)):
            shared += 1
        # Bitwise intersection is the law that must work in both locations.
        robust = min(cheapest(a & b)).bit_count()
        for law in (a, b):
            extra[robust-min(cheapest(law)).bit_count()] += 1
    overhead = sum(cost*n for cost, n in extra.items())
    return dict(ordered_pairs=len(LAWS)**2, same=len(LAWS), unequal_shared=shared,
                extra_units=dict(sorted(extra.items())), aggregate=overhead,
                mean=str(Fraction(overhead, len(WORLDS))))


if __name__ == "__main__":
    rows = list(panels())
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

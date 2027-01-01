"""Exhaust a small universe using concrete ordered partitions of quantities."""
from itertools import product
from .model import Leg, Mandate, extremes, permits, refines


def mandates():
    for k, lo, hi, n, p, t in product(range(3), range(1, 4), range(1, 4),
                                      range(1, 5), (1, 2), (0, 1)):
        if lo <= hi:
            yield Mandate(k, lo, hi, n, p, t)


def partitions(total):
    if total == 0:
        yield ()
    for first in range(1, total + 1):
        for tail in partitions(total - first):
            yield (first,) + tail


def enumerate_plans(m):
    # Construct the permitted set directly, without calling either predicate.
    choices = tuple(product(range(1, m.price + 1), range(m.deadline + 1)))
    for total in range(m.minimum, m.maximum + 1):
        for parts in partitions(total):
            if len(parts) <= m.children:
                for terms in product(choices, repeat=len(parts)):
                    yield tuple(Leg(m.key, q, p, t) for q, (p, t) in zip(parts, terms))


def audit():
    ms = list(mandates())
    sets = {m: set(enumerate_plans(m)) for m in ms}
    universe = set().union(*sets.values())
    for m in ms:
        observed = {plan for plan in universe if permits(m, plan)}
        assert observed == sets[m], m
    bits = bytearray()
    for a, b in product(ms, repeat=2):
        actual = sets[a] <= sets[b]
        assert actual == refines(a, b), (a, b)
        assert actual == all(p in sets[b] for p in extremes(a)), (a, b)
        bits.append(49 if actual else 48)
    return len(universe), bytes(bits)


if __name__ == "__main__":
    size, results = audit()
    print(f"{size} plans, {len(results)} ordered pairs, {results.count(b'1')} refinements")

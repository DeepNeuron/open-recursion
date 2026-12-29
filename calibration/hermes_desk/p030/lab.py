"""One program ranks coordinate systems, filters bills, then selects or abstains."""
from functools import lru_cache
from itertools import product

from . import panel

KEYS, FILTERS, PICKS = "PRCDAL", "SFB", "MXO"
RULES = tuple(map("".join, product(KEYS, FILTERS, PICKS)))


def read(v, order):
    return tuple(v[i] for i in order)


def rows(m, order):
    return tuple(sorted((price, read(bits, order)) for price, _, _, bits in m.values()))


@lru_cache(None)
def oracle(k, c):
    """Find all priced automorphisms directly, independent of frame minimization."""
    m = panel.menu(k, c)
    original = rows(m, panel.CASES)
    group = tuple(p for p in panel.ORDERS if rows(m, p) == original)
    winners = panel.bank(k, c)[1]
    fixed = tuple(sorted(v for v in winners if all(read(v, p) == v for p in group)))
    return group, fixed


def frame_key(m, key, p):
    if key == "P":
        return rows(m, p)
    if key == "R":
        return tuple(sorted(read(bits, p) for _, _, _, bits in m.values()))
    if key in "CD":
        return tuple(sum(price if key == "C" else 1
                         for price, _, _, bits in m.values() if bits[i] == "1") for i in p)
    if key == "A":
        return ()
    raise ValueError("Bad frame key")


@lru_cache(None)
def frames(k, c, key):
    if key == "L":
        return panel.ORDERS  # A different singleton frame on each display.
    m = panel.menu(k, c)
    values = {p: frame_key(m, key, p) for p in panel.ORDERS}
    best = min(values.values())
    return tuple(p for p in values if values[p] == best)


def shortlist(vectors, orders, gate):
    if gate == "S":
        return vectors if len(orders) == 1 else ()
    if gate == "F":
        return tuple(v for v in vectors if len({read(v, p) for p in orders}) == 1)
    if gate == "B":
        return vectors
    raise ValueError("Bad filter")


def choose(pool, order, pick):
    if not pool or (pick == "O" and len(pool) != 1):
        return None
    return (max if pick == "X" else min)(pool, key=lambda v: read(v, order))


@lru_cache(None)
def outputs(k, c, rule):
    """Every tied frame can be first by displaying its own station sequence.

    Check order disappears under row sorting or summation. We compare
    physical bills, so any realizing tree for that bill is sufficient.
    """
    if rule not in RULES:
        raise ValueError("Invalid program")
    key, gate, pick = rule
    orders = frames(k, c, key)
    vectors = tuple(panel.bank(k, c)[1])
    pool = shortlist(vectors, orders[:1] if key == "L" else orders, gate)
    return {p: choose(pool, p, pick) for p in orders}


@lru_cache(None)
def trial(k, c, rule):
    results = set(outputs(k, c, rule).values())
    fixed = oracle(k, c)[1]
    if results == {None}:
        return "miss" if fixed else "blocked"
    if len(results) == 1 and next(iter(results)) in fixed:
        return "solved"
    return "drift"


SUCCESS = ("solved", "blocked")


@lru_cache(None)
def feedback(fold, rule):
    rows = [trial(k, c, rule) for k in panel.practice(fold) for c in panel.KINDS]
    return sum(x in SUCCESS for x in rows), rows.count("miss"), rows.count("drift")

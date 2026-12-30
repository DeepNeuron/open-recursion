"""The two solvers have no access to the measurement program or evaluator."""
from itertools import product

DOMAIN = tuple(range(8))
MENU = tuple(product(range(2, 6), range(4)))
DEFAULT = tuple(int(i % 4 >= 2) for i in DOMAIN)


def point(n, d):
    if n < 0 or d not in range(4):
        raise ValueError("invalid coordinate")
    return (4 * n + d) % 8


def polynomial(coefficients, x):
    # One monomial per subset of enabled bits, including the constant.
    return sum(c for mask, c in enumerate(coefficients) if mask & x == mask) % 2


def models_a(rows):
    compatible = {}
    for c in product((0, 1), repeat=8):
        if all(polynomial(c, point(n, d)) == y for n, d, y in rows):
            key = tuple(polynomial(c, x) for x in DOMAIN)
            if key in compatible:
                raise ValueError("nonunique representation")
            compatible[key] = c
    return compatible


def models_b(rows):
    return {t for t in product((0, 1), repeat=8)
            if all(t[point(n, d)] == y for n, d, y in rows)}


def compatible(left, right):
    joint = left.keys() & right
    if not joint:
        raise ValueError("no common explanation")
    return joint


def branches(tables, query):
    i = point(*query)
    ones = sum(t[i] for t in tables)
    return len(tables) - ones, ones


def choose(tables):
    if len(tables) < 2:
        raise ValueError("no unresolved alternatives")
    return min(MENU, key=lambda q: (max(branches(tables, q)), q))


def errors(t):
    return tuple(4 * t[i] - i % 4 for i in DOMAIN)


def laws(t):
    e = errors(t)
    return {b for b in DOMAIN if all(e[i] == -e[(b-i) % 8] for i in DOMAIN)}


def summary(left, right):
    def describe(tables):
        return dict(size=len(tables), default_consistent=DEFAULT in tables,
                    forced=sorted(set.intersection(*(laws(t) for t in tables))))
    joint = compatible(left, right)
    return {key: describe(ts) for key, ts in (("a", left), ("b", right), ("joint", joint))}


def plan(a, b):
    left, right = models_a(a), models_b(b)
    joint = compatible(left, right)
    query = choose(joint)
    return dict(before=summary(left, right), query=list(query),
                splits=[[*q, *branches(joint, q)] for q in MENU])


def learn(a, b, probe):
    result = plan(a, b)
    if list(probe[:2]) != result["query"]:
        raise ValueError("not the selected experiment")
    left, right = models_a([*a, probe]), models_b([*b, probe])
    joint = compatible(left, right)
    after = summary(left, right)
    if len(joint) != 1 or not after["joint"]["forced"]:
        raise ValueError("unique table and law required")
    table, = joint
    return dict(**result, after=after, table=table, coefficients=left[table],
                errors=errors(table), selected=min(after["joint"]["forced"]))

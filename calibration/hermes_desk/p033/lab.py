"""Adjudication, exact cost oracle and uniform-prior policy replay."""
from dataclasses import dataclass
from functools import lru_cache

from . import panel as p

ALL = tuple(range(4))


def unanimous(values):
    distinct = set(values)
    return next(iter(distinct)) if len(distinct) == 1 else "?"


def targets(m):
    return tuple(unanimous(m.labels[j] for j in ALL if m.signals[j] == row)
                 for row in m.signals)


def coverage(m):
    n = targets(m).count("?")
    return "N" if n == 4 else "P" if n else "F"


def split(m, state, a):
    return tuple(tuple(i for i in state if m.signals[i][a] == bit) for bit in "01")


@lru_cache(None)
def optimum(m, state=ALL):
    """Minimum SUM over worlds, allowing arbitrary adaptive trees."""
    if len({targets(m)[i] for i in state}) <= 1:
        return 0
    return min(len(state)*price + optimum(m, left) + optimum(m, right)
               for a, price in enumerate(m.prices)
               for left, right in [split(m, state, a)] if left and right)


@dataclass(frozen=True)
class Path:
    checks: str
    answer: str
    cost: int


def follow(m, plan, world):
    if plan not in p.PLANS or world not in ALL:
        raise ValueError("Invalid plan or world")
    if plan == "N":
        return Path("", "?", 0)
    state, checks, cost = ALL, "", 0
    while True:
        answer = unanimous(m.labels[i] for i in state)
        if answer != "?" or len({m.signals[i] for i in state}) == 1:
            return Path(checks, answer, cost)
        if not checks:
            test = plan[1]
        elif len(checks) == 1:
            test = plan[2 + int(m.signals[world][p.TESTS.index(checks)])]
        else:
            test, = set(p.TESTS) - set(checks)
        a = p.TESTS.index(test)
        checks += test
        cost += m.prices[a]
        state = tuple(i for i in state if m.signals[i][a] == m.signals[world][a])


@lru_cache(None)
def evaluate(m, plan):
    paths = tuple(follow(m, plan, i) for i in ALL)
    classified = plan[0] == coverage(m)
    resolved = tuple(path.answer for path in paths) == targets(m)
    paid = sum(path.cost for path in paths)
    return dict(exact=classified and resolved and paid == optimum(m),
                classified=classified, resolved=resolved, paid=paid,
                excess=paid-optimum(m) if resolved else None, paths=paths)

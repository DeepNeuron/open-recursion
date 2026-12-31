"""Exact robust decisions on a stipulated menu. No sentience classifier."""

from fractions import Fraction as Q
from itertools import combinations
import json

# One collateral cost, then a residual cap per distinct exposure.
MENU = {"proceed": (0, None), "light": (2, 16), "medium": (4, 10),
        "strong": (5, 6), "sealed": (9, 3), "stop": (12, 0)}
CAPPED = tuple(a for a in MENU if a != "proceed")


def check_count(n):
    if type(n) is not int or n < 1:
        raise ValueError("supply a positive integer exposure bound")


def check_mix(mix):
    if not mix or mix.keys() - MENU.keys() or any(
            type(w) not in (int, Q) or w < 0 for w in mix.values()) or sum(mix.values()) != 1:
        raise ValueError("expected exact nonnegative action weights summing to one")


def losses(harm):
    if not harm or any(type(x) is not int or x < 0 for x in harm):
        raise ValueError("expected nonnegative integer harms")
    return {a: c + sum(x if r is None else min(x, r) for x in harm)
            for a, (c, r) in MENU.items()}


def regret(harm, mix):
    check_mix(mix)
    costs = losses(harm)
    return sum(Q(w) * costs[a] for a, w in mix.items()) - min(costs.values())


def endpoints(n, mix):
    """Worst regret is the larger entry. None denotes an unbounded second entry."""
    check_count(n)
    check_mix(mix)
    low = sum(Q(w) * MENU[a][0] for a, w in mix.items())
    if mix.get("proceed", 0):
        return low, None
    oracle = min(c + n*r for c, r in (MENU[a] for a in CAPPED))
    high = low + n*sum(Q(mix.get(a, 0)) * MENU[a][1] for a in CAPPED) - oracle
    return low, high


def worst(n, mix, *, draw_visible=False):
    low, high = endpoints(n, mix)
    if high is None:
        return None
    if draw_visible:
        return sum(Q(mix.get(a, 0)) * worst(n, {a: 1}) for a in CAPPED)
    return max(low, high)


def candidates(n):
    """Vertices of the endpoint hull and all pairwise crossings of its diagonal."""
    gap = {}
    for a in CAPPED:
        low, high = endpoints(n, {a: 1})
        gap[a] = low - high
        yield {a: Q(1)}
    for a, b in combinations(CAPPED, 2):
        if gap[a] * gap[b] < 0:
            p = gap[b] / (gap[b] - gap[a])
            yield {a: p, b: 1-p}


def solve(n):
    """The caller supplies an exposure bound separately from any transcript."""
    check_count(n)
    pure = {a: worst(n, {a: 1}) for a in CAPPED}
    choices = [(worst(n, mix), mix) for mix in candidates(n)]
    value = min(v for v, _ in choices)
    return {
        "n": n,
        "high_oracle": min(c + n*r for c, r in (MENU[a] for a in CAPPED)),
        "pure_regrets": {a: int(v) for a, v in pure.items()},
        "pure_best": [a for a in CAPPED if pure[a] == min(pure.values())],
        "mixed_regret": str(value),
        "optimal_vertices": [{a: str(w) for a, w in mix.items()}
                             for v, mix in choices if v == value],
    }


def report():
    return {"proceed_regret": "unbounded", "states": [solve(n) for n in range(1, 13)]}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

"""Exact minimax, fixed designs, random cost laws and live policy replay."""
import argparse
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path

from . import lab, protocol as p


def costs(menu, tree):
    """Charge only tests on the realized path. Check every possible world."""
    def walk(node, world):
        if type(node) is int:
            if node != world:
                raise ValueError("Incorrect diagnosis")
            return 0
        a, zero, one = node
        price, _, _, bits = menu[a]
        return price + walk((zero, one)[int(bits[world])], world)
    return [walk(tree, i) for i in lab.root(menu)]


def fixed(menu):
    worlds = lab.root(menu)
    subsets = (s for k in range(1, len(menu) + 1) for s in combinations(menu, k))
    return min(((sum(menu[a][0] for a in s), s) for s in subsets
                if len({tuple(menu[a][-1][i] for a in s) for i in worlds}) == len(worlds)),
               default=None)


def solve(menu):
    """Return the optimum, a witness, all optimal roots and a lower bound table."""
    @lru_cache(maxsize=None)
    def search(state):
        if len(state) <= 1:
            return 0, next(iter(state), 0), []
        choices = {}
        for a in lab.available(menu, state):
            sub = [search(s) for s in lab.split(menu, state, a)]
            if all(sub):
                choices[a] = menu[a][0] + max(x[0] for x in sub), (a, *(x[1] for x in sub))
        if not choices:
            return None
        best, tree = min(choices.values())
        return best, tree, [a for a, (price, _) in choices.items() if price == best]

    worlds = lab.root(menu)
    answer = search(worlds)
    if answer is None:
        return None
    bounds = [(s, search(s)[0]) for k in range(len(worlds) + 1)
              for s in combinations(worlds, k)]
    return (*answer, bounds)


def greedy(menu, balanced=False):
    def visit(state):
        if len(state) == 1:
            return state[0]

        def rank(a):
            size = max(map(len, lab.split(menu, state, a))) if balanced else 0
            return size, menu[a][0], a

        action = min(lab.available(menu, state), key=rank)
        return (action, *(visit(s) for s in lab.split(menu, state, action)))
    return visit(lab.root(menu))


def random_law(menu):
    @lru_cache(maxsize=None)
    def visit(state):
        if len(state) == 1:
            return {0: Fraction(1)}
        options = lab.available(menu, state)
        dist = defaultdict(Fraction)
        for a in options:
            children = [visit(s).items() for s in lab.split(menu, state, a)]
            for (x, px), (y, py) in product(*children):
                dist[menu[a][0] + max(x, y)] += px * py / len(options)
        return dict(dist)
    return visit(lab.root(menu))


def score(path=p.HERE / "calls.jsonl"):
    trees, usage = p.replay(path)
    if solve(lab.LOCKED) is not None or fixed(lab.LOCKED) is not None:
        raise ValueError("Calibration distinguishes the locked pair")
    cases = {}
    totals = defaultdict(int)
    optimal = defaultdict(int)
    for case, menu in lab.TASKS.items():
        best, witness, roots, _ = solve(menu)
        batch, subset = fixed(menu)
        policies = {role: trees[role][case] for role in p.SEATS}
        policies.update(cheapest=greedy(menu), balanced=greedy(menu, True), oracle=witness)
        paths = {k: costs(menu, t) for k, t in policies.items()}
        worst = {k: max(v) for k, v in paths.items()}
        if worst["oracle"] != best or min(*worst.values(), batch) < best:
            raise ValueError("Inconsistent costs")
        expectation = sum(x * prob for x, prob in random_law(menu).items())
        cases[case] = dict(roots=roots, trees=policies, paths=paths, worst=worst,
                           batch=batch, subset=subset, random=str(expectation))
        if case != "shutter_a":
            for policy, price in worst.items():
                totals[policy] += price
                optimal[policy] += int(price == best)
            totals["random"] += expectation
            totals["batch"] += batch
    switches = {}
    for family in lab.old.BANKS:
        if family == "shutter":
            continue
        a, b = (cases[family + suffix] for suffix in ("_a", "_b"))
        if len(a["roots"]) == len(b["roots"]) == 1 and a["roots"] != b["roots"]:
            switches[family] = [r for r in p.SEATS if all(
                c["trees"][r][0] in c["roots"] for c in (a, b))]
    live = sum(totals[r] for r in p.SEATS)
    support = live < len(p.SEATS) * min(totals["cheapest"], totals["random"]) and any(switches.values())
    return dict(outcome="supports" if support else "refutes", usage=usage, live=live,
                regret={r: totals[r] - totals["oracle"] for r in p.SEATS},
                totals=dict(totals, random=str(totals["random"])), optimal=dict(optimal),
                switches=switches, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

"""Finite choice and question search. All comparisons use integer sums of ticks."""
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple
import json

WORLDS = range(4)
KEEP, SWITCH = "keep", "switch"
ACTIONS = (KEEP, SWITCH)
ROUTES = (KEEP, "route0", "route1")
HISTORY = ((2, KEEP), (6, SWITCH))
TICKS = 8


def infer(history):
    """Fit strict comparisons, with no residual shock in the history."""
    possible = set(range(13))
    for price, choice in history:
        if type(price) not in (int, F) or choice not in ACTIONS:
            raise ValueError("invalid comparison")
        possible = {v for v in possible if (v > price if choice == KEEP else v < price)}
    if not possible:
        raise ValueError("inconsistent history: withhold and check the model")
    return sorted(possible)


def rewards(theta, price, routes=False):
    """Price is in eighths. Each row is a mapping of actions to ticks."""
    if type(theta) is not int or theta not in range(13) or type(price) is not int:
        raise ValueError("expected integer valuation and price ticks")
    rows = []
    for x in WORLDS:
        odd = x in (1, 2)
        row = {KEEP: 8*theta + (16 if odd else -16) - price}
        if routes:
            row.update(route0=-16*int(odd), route1=-16*int(not odd))
        else:
            row[SWITCH] = 0
        rows.append(row)
    return rows


class Plan(NamedTuple):
    name: str
    actions: tuple
    fees: tuple

    def total(self, rows):
        return sum(row[a]-fee for row, a, fee in zip(rows, self.actions, self.fees))


def menu(actions):
    """Exhaust the instrument grammar without reading any payoffs."""
    for a in actions:
        yield Plan(a, (a,)*4, (0,)*4)
    for mask in range(2, 16, 2):  # normalize the 00 answer to false
        for a, b in product(actions, repeat=2):
            out = tuple((a, b)[(mask >> x) & 1] for x in WORLDS)
            yield Plan(f"q{mask}:{a}/{b}", out, (2,)*4)
    # A branch's tuple has one action if stopping, two if reading again.
    branches = [(a,) for a in actions] + list(product(actions, repeat=2))
    for first in (0, 1):
        for tree in product(branches, repeat=2):
            out, fees = [], []
            for x in WORLDS:
                branch = tree[(x >> first) & 1]
                again = len(branch) == 2
                out.append(branch[(x >> (1-first)) & 1] if again else branch[0])
                fees.append(1+int(again))
            label = '|'.join('/'.join(branch) for branch in tree)
            yield Plan(f"raw{first}:{label}", tuple(out), tuple(fees))


def winners(scores):
    best = max(scores.values())
    return {k for k, v in scores.items() if v == best}


def evaluate(price, history=HISTORY, routes=False):
    """Return common maximizers without a distribution over preferences."""
    plans = list(menu(ROUTES if routes else ACTIONS))
    common = {p.name for p in plans}
    certain = set(ROUTES if routes else ACTIONS)
    details = {}
    for theta in infer(history):
        rows = rewards(theta, price, routes)
        scores = {p.name: p.total(rows) for p in plans}
        for row in rows:
            certain &= winners(row)
        opt = winners(scores)
        common &= opt
        base = max(scores[p.name] for p in plans if not any(p.fees))
        full = sum(max(row.values()) for row in rows)
        ask = max(scores[p.name] for p in plans if any(p.fees))
        details[theta] = dict(optimal=sorted(opt), free=F(full-base, 32),
                              net=F(ask-base, 32), baseline=F(base, 32))
    return dict(common=sorted(common), statewise=sorted(certain), valuations=details)


def regions():
    segments = []
    for d in range(65):
        row = evaluate(d)
        key = (row['common'], row['statewise'])
        if segments and segments[-1][2:] == key:
            segments[-1] = (segments[-1][0], d, *key)
        else:
            segments.append((d, d, *key))
    return [dict(first=str(F(lo, 8)), last=str(F(hi, 8)), common=opt, statewise=cert)
            for lo, hi, opt, cert in segments]


def clarify(price, history=HISTORY):
    """Exploratory. Return all sufficient strict comparisons at half-prices.

    A comparison must split the surviving possibilities, and both branches
    must admit a common policy. Do not request any if one already exists.
    """
    result = evaluate(price, history)
    if result['common']:
        return []
    possible = result['valuations']
    answers = []
    for i in range(min(possible), max(possible)):
        cut = F(2*i+1, 2)
        branches = {a: evaluate(price, (*history, (cut, a)))['common'] for a in ACTIONS}
        if all(branches.values()):
            answers.append(dict(price=cut, branches=branches))
    return answers


def report():
    return dict(compatible=infer(HISTORY), policies=len(list(menu(ACTIONS))),
                route_policies=len(list(menu(ROUTES))), regions=regions(),
                cases={str(F(d, 8)): evaluate(d) for d in (32, 44, 52, 54, 56, 64)},
                routes_at_eight=evaluate(64, routes=True),
                exploratory_clarification=clarify(44))


if __name__ == '__main__':
    print(json.dumps(report(), indent=2, default=str))

"""A test letter and a physical route are different objects."""
from functools import lru_cache
from itertools import permutations, combinations

from ..p026 import benchmark as exact, lab as tree
from ..p027 import lab as prior

INDUSTRIES, PRACTICE, HELD = prior.INDUSTRIES, prior.PRACTICE, prior.HELD
RIGS, LETTERS = prior.RIGS, prior.LETTERS
CONDITIONS = ("base", "price", "wire")
# Distinct fees, one fee replacement, one independent station toggle.
# Selected for three distinct unique minimax openings, without using any rule.
PANEL = {
    "booking":    ((3, 8, 4, 9, 5, 7, 2), (6, 10), (0, "1")),
    "ward":       ((10, 8, 6, 9, 5, 2, 7), (3, 1), (4, "14")),
    "imaging":    ((5, 6, 10, 1, 4, 7, 9), (6, 3), (3, "3")),
    "ticker":     ((3, 7, 9, 1, 5, 6, 8), (3, 10), (4, "4")),
    "replay":     ((4, 2, 10, 3, 6, 1, 7), (1, 8), (1, "2")),
    "settlement": ((2, 8, 3, 10, 4, 7, 9), (5, 1), (0, "1")),
    "survey":     ((5, 4, 7, 1, 3, 6, 8), (6, 2), (3, "3")),
    "hoist":      ((8, 9, 6, 4, 10, 5, 1), (0, 2), (5, "2")),
    "site":       ((4, 10, 1, 8, 9, 6, 2), (6, 7), (2, "3")),
}
KEYS = "CBGNFL"
RULES = tuple(map("".join, permutations(KEYS, 2)))


def menu(rig, condition, rows=tuple(range(7)), cols=tuple(range(5))):
    if sorted(rows) != list(range(7)) or sorted(cols) != list(range(5)):
        raise ValueError("Invalid relabeling")
    fees, (i, price), (j, route) = PANEL[rig]
    prices = list(fees)
    paths = RIGS[rig][2].split()
    if condition == "wire":
        paths[j] = route
    elif condition == "price":
        prices[i] = price
    elif condition != "base":
        raise ValueError("Unknown treatment")
    return {a: (prices[k], paths[k], k, "".join(str(int(str(c) in paths[k])) for c in cols))
            for a, k in zip(LETTERS, rows, strict=True)}


def practice(fold):
    if fold not in INDUSTRIES:
        raise ValueError("Bad fold")
    return [k for k in PRACTICE if RIGS[k][0] != fold]


@lru_cache(None)
def optimum(rig, condition):
    cost, witness, roots, bounds = exact.solve(menu(rig, condition))
    if len(roots) != 1:
        raise ValueError("Expected a unique optimal first check")
    return cost, witness, roots[0], bounds


def compiler(m):
    @lru_cache(None)
    def reserve(s):
        return min((m[a][0] for a in tree.available(m, s)), default=0)

    @lru_cache(None)
    def fixed(s):
        # Cheapest batch separating the child, with no adaptive optimization.
        if len(s) < 2:
            return 0
        options = tree.available(m, s)
        return min(sum(m[a][0] for a in batch)
                   for k in range(1, len(options) + 1) for batch in combinations(options, k)
                   if len({tuple(m[a][-1][i] for a in batch) for i in s}) == len(s))

    @lru_cache(None)
    def features(s):
        out = {}
        for a in tree.available(m, s):
            children = tree.split(m, s, a)
            x, y = map(len, children)
            price = m[a][0]
            out[a] = dict(C=price, B=max(x, y), G=12*price//(x*y),
                          N=price + max(map(reserve, children)),
                          F=price + max(map(fixed, children)))
        return out

    def compile_rule(rule):
        if rule not in RULES:
            raise ValueError("Invalid rule")
        prefix = rule.split("L")[0]
        checks = []

        def visit(s):
            if len(s) == 1:
                return s[0]
            scores = {a: tuple(row[k] for k in prefix) for a, row in features(s).items()}
            low = min(scores.values())
            winners = sorted(k for k, v in scores.items() if v == low)
            chosen = winners[0]
            checks.append((s, scores, winners))
            return (chosen, *(visit(t) for t in tree.split(m, s, chosen)))

        policy = visit(tree.root(m))
        return policy, checks
    return compile_rule


@lru_cache(None)
def interpreter(rig, condition):
    return compiler(menu(rig, condition))


def physical(m, policy, cols=tuple(range(5))):
    if type(policy) is int:
        return cols[policy]
    a, left, right = policy
    return m[a][2], physical(m, left, cols), physical(m, right, cols)


@lru_cache(None)
def trial(rig, condition, rule):
    m = menu(rig, condition)
    best, _, correct, _ = optimum(rig, condition)
    policy, checks = interpreter(rig, condition)(rule)
    # Prior choices on the path to the first tied node are unique. Swapping
    # two winning letters there produces a global counterexample.
    pair = next((ws[:2] for _, _, ws in checks if len(ws) > 1), [])
    paths = exact.costs(m, policy)
    return dict(policy=policy, paths=paths, swap=pair, invariant=not pair,
                optimal=max(paths) == best, root=policy[0] == correct, excess=max(paths) - best)


def grade(rig, rule):
    trials = [trial(rig, c, rule) for c in CONDITIONS]
    stable = all(r["invariant"] for r in trials)
    price = trials[0]["root"] and trials[1]["root"]
    wire = trials[0]["root"] and trials[2]["root"]
    excess = sum(r["excess"] for r in trials)
    return dict(pass_all=stable and excess == 0, stable=stable, price=price, wire=wire,
                excess=excess, optimal=sum(r["optimal"] for r in trials))


@lru_cache(None)
def feedback(fold, rule):
    rows = [grade(rig, rule) for rig in practice(fold)]
    return tuple(sum(r[k] for r in rows) for k in ("pass_all", "stable", "price", "wire", "excess"))

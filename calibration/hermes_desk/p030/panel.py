"""Build fresh physical layouts before eliciting any proposal."""
from functools import lru_cache
from itertools import combinations, product

from ..p021.protocol import digest
from ..p029 import lab as prior

INDUSTRIES, PRACTICE, HELD, practice = prior.INDUSTRIES, prior.PRACTICE, prior.HELD, prior.practice
CASES, ORDERS = prior.CASES, prior.COLUMNS
KINDS = ("rigid", "rescue", "blocked")
SWAP = (1, 0, 2, 3, 4)


def move(route, order):
    return "".join(sorted(str(order[int(i)]) for i in route))


def shape(routes, order):
    return tuple(sorted(move(r, order) for r in routes))


def efficient(routes, fees):
    """All total-minimal bills, then intersect with the independent worst bound."""
    masks = [sum(1 << int(i) for i in r) for r in routes]

    @lru_cache(None)
    def solve(s):
        if s.bit_count() == 1:
            return 0, 0, {(0,)*5}
        worst = total = float("inf")
        vectors = set()
        for mask, price in zip(masks, fees, strict=True):
            x, y = mask & s, s & ~mask
            if not x or not y:
                continue
            a, b, u = solve(x)
            c, d, v = solve(y)
            worst = min(worst, price + max(a, c))
            t = price*s.bit_count() + b + d
            if t < total:
                total, vectors = t, set()
            if t == total:
                for left, right in product(u, v):
                    vectors.add(tuple(left[i] + right[i] + price*((s >> i) & 1) for i in CASES))
        return worst, total, vectors

    w, t, vs = solve(31)
    return (w, t), vs, {v for v in vs if max(v) == w}


def tariffs(routes, symmetries):
    result = {}
    for symmetric in (True, False):
        for draw in range(150):
            fees = tuple(1 + int(digest(["030", routes, draw,
                         min(r, move(r, SWAP)) if symmetric else r]), 16) % 4 for r in routes)
            group = [p for p in symmetries if all(fees[routes.index(move(r, p))] == price
                                                  for r, price in zip(routes, fees, strict=True))]
            if len(group) != 1 + symmetric:
                continue
            _, totals, opt = efficient(routes, fees)
            if len(opt) < 2:
                continue
            if not symmetric:
                result["rigid"] = fees
                break
            fixed = {v for v in opt if v[0] == v[1]}
            if fixed and fixed != opt:
                result.setdefault("rescue", fees)
            elif not any(v[0] == v[1] for v in totals):
                result.setdefault("blocked", fees)
            if len(result) == 2:
                break
        if symmetric and len(result) != 2:
            break
    return result


def layouts():
    paths = ["".join(x) for n in (1, 2) for x in combinations("01234", n)]
    seen = {min(shape(info[2].split(), p) for p in ORDERS) for info in prior.RIGS.values()}
    for routes in sorted(combinations(paths, 7), key=lambda r: digest(["030", r])):
        if set(routes) != set(shape(routes, SWAP)):
            continue
        if len({tuple(i in r for r in routes) for i in "01234"}) != 5:
            continue
        forms = {p: shape(routes, p) for p in ORDERS}
        key = min(forms.values())
        if key in seen:
            continue
        seen.add(key)
        fees = tariffs(routes, [p for p in ORDERS if forms[p] == tuple(sorted(routes))])
        if len(fees) == len(KINDS):
            yield routes, fees


# Keep only the fictional domain and station names from the earlier desk.
PANEL = dict(zip(prior.RIGS, layouts()))
if len(PANEL) != 9:
    raise ValueError("Incomplete panel")


def menu(rig, kind):
    routes, tariffs_by_kind = PANEL[rig]
    return {a: (price, route, j, "".join(str(int(str(i) in route)) for i in CASES))
            for j, (a, price, route) in enumerate(zip(prior.LETTERS, tariffs_by_kind[kind],
                                                      routes, strict=True))}


@lru_cache(None)
def bank(rig, kind):
    """Independent full tree enumeration, retaining one attainable tree per bill."""
    m = menu(rig, kind)
    tree = prior.old.tree

    def grow(s):
        if len(s) == 1:
            yield s[0]
            return
        for a in tree.available(m, s):
            x, y = tree.split(m, s, a)
            for l, r in product(grow(x), grow(y)):
                yield a, l, r

    trees = {tuple(prior.old.exact.costs(m, t)): t for t in grow(CASES)}
    best = min(map(max, trees)), min(map(sum, trees))
    winners = {v: t for v, t in trees.items() if (max(v), sum(v)) == best}
    routes, prices = PANEL[rig]
    minima, _, vectors = efficient(routes, prices[kind])
    if minima != best or winners.keys() != vectors:
        raise ValueError("DP and full enumeration disagree")
    return best, winners

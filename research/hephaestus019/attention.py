"""Moral attention on a synthetic, labeled set of possible urgent subjects."""

from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import product
import json


def subsets(cell):
    sub = cell
    while sub:
        yield sub
        sub = (sub - 1) & cell
    yield 0


def splits(cell, menu):
    """Unordered nontrivial cuts, represented by the side with the first bit."""
    if menu not in ("all", "prefix", "singleton"):
        raise ValueError("unknown question menu")
    for left in subsets(cell):
        if left == cell or not (left & (cell & -cell)):
            continue
        right = cell ^ left
        if menu == "singleton" and min(left.bit_count(), right.bit_count()) > 1:
            continue
        if menu == "prefix" and left.bit_length() > (right & -right).bit_length():
            continue
        yield left, right


def validate(n, credits, H, D):
    if any(type(x) is not int or x < 1 for x in (n, credits, H, D)):
        raise ValueError("expected positive integer counts, credits and losses")


def capacity(b):
    return 0 if b == 0 else 2**(b-1)


def formula(n, credits, H, D):
    validate(n, credits, H, D)
    if n <= capacity(credits-1):
        return 0
    return min(H, D) if n <= capacity(credits) else H


def direct(cell, credits, H, D, guarantee):
    """Enumerate all terminal protections, including unused credits."""
    for keep in (False, True):
        if guarantee and not keep:
            continue
        for protected in subsets(cell):
            if protected.bit_count() + keep <= credits:
                yield protected, keep, (0 if keep else D) + (0 if protected == cell else H)


def solve(n, credits, H, D, menu="all", guarantee=False):
    """Bellman search over labeled states. The analytic formula is unused."""
    validate(n, credits, H, D)
    full = (1 << n) - 1

    @cache
    def values(cell, b):
        acts = {"direct": min((v for _, _, v in direct(cell, b, H, D, guarantee)),
                              default=float("inf"))}
        if b:
            for left, right in splits(cell, menu):
                acts[left] = max(min(values(side, b-1).values()) for side in (left, right))
        return acts

    options = values(full, credits)
    best = min(options.values())
    return {"loss": best, "direct": options["direct"],
            "required": best < options["direct"],
            "first": sorted(c for c in options if c != "direct" and options[c] == best)}


@dataclass(frozen=True)
class Plan:
    # Terminal cells partition the urgent identities. A union of cells is learnable.
    cells: tuple
    protected: int
    skipped: int  # worlds in which the dependent goes unprotected
    first: int    # 0 for immediate allocation

    def losses(self, H, D):
        return tuple(H * (not (self.protected & bit)) + D * bool(self.skipped & bit)
                     for bit in (1, 2, 4, 8))

    def determines(self, fact):
        return all((cell & fact) in (0, cell) for cell in self.cells)


@cache
def plans(cell=15, b=3, menu="all"):
    """Target trees, retaining multiplicities even for identical loss vectors."""
    out = [Plan((cell,), protected, 0 if keep else cell, 0)
           for protected, keep, _ in direct(cell, b, 1, 1, False)]
    if b:
        for l, r in splits(cell, menu):
            for x, y in product(plans(l, b-1, menu), plans(r, b-1, menu)):
                out.append(Plan(x.cells + y.cells, x.protected | y.protected,
                                x.skipped | y.skipped, l))
    return tuple(out)


def label(mask):
    return "".join(c for i, c in enumerate("ABCD") if mask & (1 << i))


def target(menu="all", H=9, D=4, guarantee=False):
    validate(4, 3, H, D)
    trees = [p for p in plans(menu=menu) if not guarantee or not p.skipped]
    best = min(max(p.losses(H, D)) for p in trees)
    opts = [p for p in trees if max(p.losses(H, D)) == best]
    facts = [label(q) for q, _ in splits(15, "all") if all(p.determines(q) for p in opts)]
    return {"menu": menu, "guarantee": guarantee, "trees": len(trees),
            "worst": best, "optima": len(opts), "direct_optima": sum(not p.first for p in opts),
            "first_sides": sorted({label(p.first) for p in opts if p.first}),
            "forced_facts": sorted(facts),
            "terminal_partitions": sorted({"/".join(sorted(map(label, p.cells))) for p in opts})}


def lottery(H, D):
    """Uniform-world lower bound and matching explicit strategies."""
    validate(4, 3, H, D)
    floor = min(Fraction(sum(p.losses(H, D)), 4) for p in plans())
    coin = [Plan((15,), mask, 0, 0).losses(H, D) for mask in (3, 12)]
    direct_coin = max(Fraction(x+y, 2) for x, y in zip(*coin))
    ask = Plan((3, 12), 15, 15, 3).losses(H, D)
    if floor != min(direct_coin, max(ask)):
        raise AssertionError("lower bound unattained")
    return {"H": H, "D": D, "private": str(floor), "visible": target(H=H, D=D)["worst"],
            "direct_coin": str(direct_coin), "ask": max(ask)}


def report():
    return {"H": 9, "D": 4,
            "grid": [[solve(n, b, 9, 4)["loss"] for b in range(1, 7)] for n in range(1, 9)],
            "target": [target(), target("prefix"), target("singleton"), target(guarantee=True)],
            "lotteries": [lottery(h, 4) for h in (3, 4, 6, 8, 9)]}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

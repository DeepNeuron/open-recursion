"""Zero-error design from raw supports. No line structure in the optimizer."""
from functools import cache
from itertools import combinations, product
import json

PRICES = (2, 3, 6, 2, 5, 4, 3)
BITS = tuple(1 << i for i in range(7))
MASKS = range(128)
CHECKS = (85, 102, 120)


def syndrome(y):
    return sum(((h & y).bit_count() % 2) << i for i, h in enumerate(CHECKS))


def shots(weight):
    for a, b, c in product(range(2), repeat=3):
        word = (85 * a) ^ (102 * b) ^ (120 * c)
        for sites in combinations(BITS, weight):
            yield word ^ sum(sites)


A, B = (frozenset(shots(t)) for t in (1, 2))


def support(outputs, mask):
    return {(syndrome(y), y & mask) for y in outputs}


def channels(mask):
    return [i for i, bit in enumerate(BITS, 1) if bit & mask]


def cost(mask, prices=PRICES):
    return sum(prices[i-1] for i in channels(mask))


def fixed(prices=PRICES):
    good = {m for m in MASKS if support(A, m).isdisjoint(support(B, m))}
    robust = {m for m in good if all((m & ~q) in good for q in BITS)}
    lines = {m for m in MASKS if m.bit_count() == 3 and syndrome(m) == 0}
    for required, winners in enumerate((good, robust), 1):
        if winners != {m for m in MASKS if all(
                (m & line).bit_count() >= required for line in lines)}:
            raise ValueError("line criterion disagrees with support test")

    def best(group):
        optimum = min(cost(m, prices) for m in group)
        return dict(feasible=len(group), price=optimum,
                    panels=[channels(m) for m in sorted(group) if cost(m, prices) == optimum])
    return best(good), best(robust)


def adaptive(prices=PRICES, erasure=True):
    """The state includes all compatible raw words and unattempted channels."""
    @cache
    def value(a, b, remaining, spare):
        if not a or not b:
            return 0
        choices = []
        for i, bit in enumerate(BITS):
            if not remaining & bit:
                continue
            rest = remaining ^ bit
            branches = [value(frozenset(x for x in a if (x & bit) == v),
                              frozenset(x for x in b if (x & bit) == v),
                              rest, spare) for v in (0, bit)]
            if spare:
                branches.append(value(a, b, rest, False))
            choices.append(prices[i] + max(branches))
        return min(choices, default=float("inf"))

    return [value(frozenset(x for x in A if syndrome(x) == s),
                  frozenset(x for x in B if syndrome(x) == s), 127, erasure)
            for s in range(1, 8)]


def run(y, erased=0):
    """0 denotes no loss. Fallback uses only the observed erasure location."""
    paid, seen = 0, {}
    target = (1, 6, 7)
    for i in target:
        paid += PRICES[i-1]
        if i == erased:
            target = (1, 4, 5) if i == 6 else (2, 4, 6)
            break
        seen[i] = (y >> (i-1)) & 1
    for i in target:
        if i not in seen:
            paid += PRICES[i-1]
            seen[i] = (y >> (i-1)) & 1
    label = (sum(seen[i] for i in target) + (syndrome(y) in target)) % 2
    return label, paid


def report():
    nominal, protected = fixed()
    prices = {}
    for lost in (0, 1, 6, 7):
        outcomes = {(run(y, lost)[0] == label, run(y, lost)[1])
                    for label in (0, 1) for y in shots(label + 1)}
        if len(outcomes) != 1 or not next(iter(outcomes))[0]:
            raise ValueError((lost, outcomes))
        prices[str(lost)] = next(iter(outcomes))[1]
    return dict(fixed=nominal, protected=protected, feedback_by_syndrome=adaptive(),
                policy_cost_by_loss=prices, no_loss_by_syndrome=adaptive(erasure=False))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, allow_nan=False))

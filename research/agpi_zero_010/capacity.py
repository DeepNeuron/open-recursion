"""Finite ecology. Money is counted in twentieths in the policy comparisons."""
from collections import Counter
from itertools import product
from random import Random

SIZES = range(1, 5)
RULES = tuple(product((0, 1), SIZES, SIZES))


def frontier(k):
    """Forward optimization over encoders, conditional updates and shared readout."""
    codes = list(product(range(k), repeat=4))
    early = late = 10**6
    for decoder in product(range(4), repeat=k):
        costs = []
        for mask in (1, 2):
            price = [[4 * (s != 0) + 39 * bool((h ^ word) & mask)
                      + 2 * bool((h ^ word) & (3-mask))
                      for s, word in enumerate(decoder)] for h in range(4)]
            # For each group of indistinguishable histories, choose one final state.
            groups = {block: min(sum(price[h][s] for h in block) for s in range(k))
                      for block in (tuple(i for i in range(4) if bits >> i & 1)
                                    for bits in range(16))}
            costs.append([4 - enc.count(0) + sum(groups[tuple(i for i in range(4)
                          if enc[i] == x)] for x in set(enc)) for enc in codes])
        a, b = costs
        early = min(early, min(a) + min(b))
        late = min(late, min(x+y for x, y in zip(a, b)))
    return early, late


def scores(curves, q=9, fee=2, price=10, uses=1):
    """q correct forecasts out of ten per timing. Construction and fee paid once."""
    def bill(k, t):
        return price*k + uses*curves[k-1][t]

    def total(buy, a, b):
        if not buy:
            return 10 * (bill(a, 0) + bill(a, 1))
        return (20*fee + q*(bill(a, 0) + bill(b, 1))
                + (10-q)*(bill(b, 0) + bill(a, 1)))
    return {g: total(*g) for g in RULES}


def label(rule):
    return ''.join(map(str, rule))


def optima(cost):
    answer = {}
    for buy, name in enumerate(("fixed", "paid")):
        pool = [g for g in RULES if g[0] == buy]
        best = min(cost[g] for g in pool)
        # Collapse the unused third locus for fixed rules only.
        ties = {label(g) if buy else str(g[1]) for g in pool if cost[g] == best}
        answer[name] = {"loss_x20": best, "choices": sorted(ties)}
    return answer


def run(seed, cost, neutral=False):
    rng = Random(seed)
    pop = [(0, 1, 1)] * 64
    rank = dict.fromkeys(cost, 0) if neutral else cost
    for _ in range(60):
        children = []
        for _ in pop:
            contestants = [rng.choice(pop) for _ in range(3)]
            child = list(min(contestants, key=rank.__getitem__))
            if rng.randrange(4) == 0:
                j = rng.randrange(3)
                if j == 0:
                    child[0] ^= 1
                else:
                    child[j] = max(1, min(4, child[j] + rng.choice((-1, 1))))
            children.append(tuple(child))
        pop = children
    counts = Counter(pop)
    mode = min(counts, key=lambda g: (-counts[g], g))
    # Mean over the realized final population and both equally likely predictions.
    mean = sum(a + (b if buy else a) for buy, a, b in pop) / (2*len(pop))
    return [label(mode), counts[mode], mean, cost[mode]]


def recovery():
    """A lookup decoder can exist exactly when observable keys are unique."""
    good, erased = [], []
    for code in product((0, 1), repeat=4):
        if len(set(code)) == 4:
            erased.append(label(code))
        if all(len({(code[h], (h >> j) & 1) for h in range(4)}) == 4 for j in (0, 1)):
            good.append(label(code))
    failures = {}
    for text in good:
        misses = 0
        for j in (0, 1):
            decode = {(text[h], (h >> j) & 1): h for h in range(4)}
            misses += sum(decode[text[h], 1-((h >> j) & 1)] != h for h in range(4))
        failures[text] = misses
    return {"one_survivor": good, "erased": erased, "wrong_survivor_errors_of_8": failures}


def report():
    curves = [frontier(k) for k in SIZES]
    arms = {}
    for name, q in (("primary", 9), ("neutral", 9), ("chance", 5), ("reversed", 1)):
        cost = scores(curves, q)
        rows = [run(seed, cost, name == "neutral") for seed in range(32)]
        arms[name] = {"by_seed": rows, "hits": sum(r[3] == min(cost.values()) for r in rows)}
    frozen = min(RULES, key=scores(curves).__getitem__)
    return {
        "early_late": curves, "arms": arms, "recovery": recovery(),
        "frozen_reversed_x20": scores(curves, 1)[frozen],
        "accuracy_tenths": [optima(scores(curves, q)) for q in range(11)],
        "fee": {str(f): optima(scores(curves, fee=f)) for f in (0, 2, 5, 8)},
        "uses_at_price_40": {str(n): optima(scores(curves, price=40, uses=n))
                             for n in (1, 4, 32)},
    }


if __name__ == "__main__":
    import json
    print(json.dumps(report(), sort_keys=True, indent=1))

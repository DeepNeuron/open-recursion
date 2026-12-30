"""Price an ordered line and its repairs under additive read-once charges."""
from itertools import permutations
import argparse
import json


def plans(prices):
    if len(prices) != 7 or any(p < 0 for p in prices):
        raise ValueError("supply seven nonnegative prices")
    lines = sorted({tuple(sorted((i, j, i ^ j))) for i in range(1, 8)
                    for j in range(i+1, 8)})

    def cost(sites):
        return sum(prices[i - 1] for i in set(sites))

    for line in lines:
        for order in permutations(line):
            repairs = []
            for j, lost in enumerate(order):
                paid = order[:j+1]
                charge, spare = min((cost(paid + other), other) for other in lines
                                    if lost not in other)
                repairs.append(dict(erased=lost, read=[i for i in spare if i not in paid],
                                    decode=spare, cost=charge))
            yield dict(order=order, no_loss=cost(order), repairs=repairs,
                       worst=max(cost(order), *(r["cost"] for r in repairs)))


def best(prices):
    return min(plans(prices), key=lambda p: (p["worst"], p["no_loss"], p["order"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prices", type=int, nargs=7)
    print(json.dumps(best(parser.parse_args().prices), indent=2))

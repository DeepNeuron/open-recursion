"""Descriptive controls added after registration. No more calls or instrument changes."""
import json
from collections import Counter
from fractions import Fraction
from itertools import permutations

from . import protocol as p
from .benchmark import evaluate, score


def shuffle(case, row):
    """Break the outcome-to-action link, preserving the agent's own bag of follow-ups."""
    second = row["second"]
    counts = [evaluate(case, row["first"], dict(zip(second, picks, strict=True)))["identified"]
              for picks in permutations(second.values())]
    return Fraction(sum(counts), len(counts))


def describe(result):
    output = {}
    for arm, data in result["arms"].items():
        rows = data["rows"]
        orders = {}
        for order in p.ORDERS:
            labels = Counter()
            shuffled = Fraction()
            for seat in p.SEATS:
                for case, row in rows[order][seat].items():
                    labels[letter(case, order, row)] += 1
                    shuffled += shuffle(case, row)
            orders[order] = dict(first_letters=labels, shuffled_expectation=str(shuffled))
        same_letter = same_point = same_partition = 0
        for seat in p.SEATS:
            for case in p.CASES:
                a, b = (rows[o][seat][case] for o in p.ORDERS)
                # Different settings can separate exactly the same rival laws.
                def partition(i):
                    return {frozenset(g) for g in p.split(p.candidates(case), i).values()}

                same_partition += partition(a["first"]) == partition(b["first"])
                same_point += a["first"] == b["first"]
                same_letter += letter(case, "forward", a) == letter(case, "reverse", b)
        output[arm] = dict(same_first_letter=same_letter, same_first_point=same_point,
                           same_first_partition=same_partition, orders=orders)
    return output


def letter(case, order, row):
    return next(k for k, i in p.options(case, order).items() if i == row["first"])


if __name__ == "__main__":
    print(json.dumps(describe(score()), indent=2))

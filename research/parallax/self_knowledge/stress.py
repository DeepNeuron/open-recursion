"""Exploratory sensitivity to message noise, stale decoders and role assignment."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
import desk
import paired


def losses(q):
    # Symmetric channel with known q, each live self cell has two
    # possible diagnoses. Error mass is measured in units of one state.
    simple = 2*q
    skew = min(3*q, 1)
    return dict(bit_error=str((3*simple+skew)/24),
                joint_error=str((simple+skew)/8),
                excess_shutdown=str(simple/24))


def naive(q):
    # Keep decoding as if the received bit were perfectly reliable.
    totals = [0, 0, 0]
    for s in desk.STATES:
        for flip, weight in ((0, 1-q), (1, q)):
            t = desk.bit(114, s) ^ flip
            code = 0 if not desk.runs(s) else 4 if t else 3 if desk.bit(30, s) else 0
            action = 2 if code == 3 else 4
            for i, value in enumerate(desk.loss(desk.signature(s), (code, code, action))):
                totals[i] += weight*value
    return [str(F(v, n)) for v, n in zip(totals, (24, 8, 24), strict=True)]


def run():
    points = [F(k, 100) for k in range(51)] + [F(1, 3), F(2, 9)]
    for q in points:
        exact = paired.pair(30, 114, q)
        assert losses(q) == exact["A_self"] == exact["B_self"]
        assert (F(losses(q)["joint_error"]) < F(1, 8)) == (5*q < 1)
    winning = Counter()
    for u, v in product(desk.SENSORS, repeat=2):
        if desk.shape(u) != desk.shape(v):
            continue
        if desk.classify(desk.evaluate((u,)), desk.evaluate((v,))) == "partner":
            if desk.evaluate((u, v)) == desk.ZERO:
                winning[v] += 1
    # If the two targets need not have identical instruments, their
    # matched orientations are independent. Count, without assigning
    # a probability law to naturally occurring observers.
    c = desk.census()
    return dict(checked_error_rates=len(points), partner_masks=dict(sorted(winning.items())),
                separate_designs=dict(total=c["pairs"]**2,
                                      both_strict=c["counts"]["partner"]**2,
                                      both_strict_exact=c["exact"]["partner"]**2),
                calibrated={str(q): losses(q) for q in (F(0), F(1, 5), F(1, 3), F(1, 2))},
                fixed_decoder={str(q): naive(q) for q in (F(0), F(1, 5), F(1, 3), F(1, 2), F(1))})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

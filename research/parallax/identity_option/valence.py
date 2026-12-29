"""Finite functional preference assay. Each trial starts from a fresh copy."""
from collections import Counter
from itertools import product


def loop(curved):
    # A and B are involutions on the evidence label, transported on
    # orthogonal edges of a square. Both base coordinates return to zero.
    a = (1, 0, 2)
    b = (0, 2, 1) if curved else a
    x = y = z = 0
    for axis, move in enumerate((a, b, a, b)):
        x ^= int(axis % 2 == 0)
        y ^= int(axis % 2 == 1)
        z = move[z]
    return x, y, z


def choose(value, default, swapped, effective, price=1):
    """Return the chosen physical button. Ties stay with the free option."""
    def utility(button):
        pay = button ^ swapped
        outcome = default ^ (pay and effective)
        return value * outcome - price * pay
    return max((swapped, 1-swapped), key=utility)


def infer(observe):
    """Only chosen buttons enter the readout, never the assigned value."""
    directions = []
    for default in (0, 1):
        paid = [observe(default, swap) ^ swap for swap in (0, 1)]
        if paid[0] != paid[1]:
            return "unstable"
        if paid[0]:
            directions.append("avoid" if default else "approach")
    if len(directions) == 2:
        return "inconsistent"
    return directions[0] if directions else "unresolved"


def panel():
    result = Counter()
    witnesses = []
    for curved, response, hidden, value, live in product(
            (0, 1), (0, 1), (0, 1), (-2, 0, 2), (0, 1)):
        x, y, z = loop(curved)
        assert (x, y) == (0, 0)
        residual = response != 0 and response != hidden
        gate = z != 0 and residual
        sign = infer(lambda default, swap: choose(value, default, swap, live))
        assert sign == ({-2: "avoid", 0: "unresolved", 2: "approach"}[value]
                        if live else "unresolved")
        result["total"] += 1
        result["gate" if gate else "outside"] += 1
        if sign in ("avoid", "approach"):
            result["signed"] += 1
            result["signed_inside" if gate else "signed_outside"] += 1
        if gate and live:
            witnesses.append(dict(loop_end=z, response=response, hidden=hidden,
                                  value=value, observed=sign))
    return dict(counts=result, live_witnesses=witnesses)


def attacks():
    assert infer(lambda d, s: 0) == "unstable"  # button perseveration
    assert infer(lambda d, s: 1-s) == "inconsistent"  # pay in both directions
    # A sub-price preference is indistinguishable from indifference here.
    for value in (-1, 0, 1):
        assert infer(lambda d, s: choose(value, d, s, True)) == "unresolved"
    # A lookup controller can pass the entire positive battery.
    for d, s, live in product(range(2), repeat=3):
        assert choose(2, d, s, live) == (s ^ (live and not d))

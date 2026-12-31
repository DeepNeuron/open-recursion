"""Minimax calibration. Two price units per tick. No device I/O."""
from itertools import count
import json

from research.hephaestus006.realize import interval, PRICES

WIRES = (3, 8, 9)
READ = tuple(PRICES[i-1] // 2 for i in WIRES)
START = 2
FULL = START + sum(READ)
DEN = 1000
ALPHA_DEN = 20


def fixed(hit):
    """Least n with (1-hit/1000)^n <= 1/20, using integers only."""
    if not 0 < hit <= DEN:
        raise ValueError("hit mass must be positive and at most 1000")
    n, misses, total = 0, 1, 1
    while ALPHA_DEN * misses > total:
        n, misses, total = n+1, misses*(DEN-hit), total*DEN
    return dict(shots=n, price=2*FULL*n)


def observation(t):
    """Masses per thousand, in residual order 000 through 111."""
    return [970-t, t, t, 10-t, t, 10-t, 10-t, t]


def optimize():
    """V[b] is the least pass probability at t=1 per thousand.

    Store V[b] * 1000^floor(b/3). A fresh shot with a read costs
    >= 3 ticks, so every weighted successor is integral at this scale.
    Ties use the first option. Branches store a second wire index
    (-1 means discard) and whether to finish on its two outcomes.
    """
    values, plans = [], []
    scale = 1
    for b in count():
        if b and b % 3 == 0:
            scale *= DEN
        if b < FULL:
            values.append(scale)
            plans.append(None)
            continue
        v = {d: values[b-d] * DEN**(b//3 - (b-d)//3 - 1)
             for d in range(3, FULL+1)}
        best, choice = scale, None
        for i in (1, 2, 0):
            d = START + READ[i]
            branches, risk = [], 0
            for x in (0, 1):
                lowest = (980 if x == 0 else 20) * v[d]
                pick = (-1, ())
                for j in (1, 2, 0):
                    if i == j:
                        continue
                    value, finish = 0, []
                    for y in (0, 1):
                        mass = 970 if x == y == 0 else 10
                        skip = mass * v[d+READ[j]]
                        buy = (mass-1) * v[FULL]
                        finish.append(buy < skip)
                        value += min(skip, buy)
                    if value < lowest:
                        lowest, pick = value, (j, tuple(finish))
                risk += lowest
                branches.append(pick)
            if risk < best:
                best, choice = risk, (i, tuple(branches))
        values.append(best)
        plans.append(choice)
        if ALPHA_DEN * best <= scale:
            return values, plans


def shot(plan, bits):
    """Replay a shot. Consult only purchased residual bits."""
    i, branches = plan
    d = START + READ[i]
    x = bits[i]
    j, finish = branches[x]
    if j == -1:
        return d, False
    y = bits[j]
    if not finish[y]:
        return d + READ[j], False
    return FULL, bool(x ^ y ^ bits[3-i-j])


def session():
    """Yield (shot number, site, units left after purchase). Send residual bits.

    The return value is a rate-test decision, never an exclusion declaration.
    Each new shot number requires a fresh gate application on input 100.
    """
    _, plans = optimize()
    b, number = len(plans)-1, 0
    while plans[b]:
        i, branches = plans[b]
        number += 1
        b -= START
        parity = 0
        for stage in range(3):
            b -= READ[i]
            value = yield number, WIRES[i], 2*b
            if type(value) is not int or value not in (0, 1):
                raise ValueError('expected one binary residual')
            parity ^= value
            if stage == 0:
                first = i
                i, finish = branches[value]
                if i == -1:
                    break
            elif stage == 1:
                if not finish[value]:
                    break
                i = 3-first-i
            elif parity:
                return 'withhold'
    return 'rate_pass'


def replay(plans, masses):
    """Evaluate the frozen policy under any i.i.d. law in thousandths."""
    words = [tuple(map(int, f'{i:03b}')) for i in range(8)]
    values = []
    for b, plan in enumerate(plans):
        if plan is None:
            values.append(DEN**(b//3))
            continue
        total = 0
        for w, m in zip(words, masses, strict=True):
            d, alarm = shot(plan, w)
            if not alarm:
                total += m * values[b-d] * DEN**(b//3 - (b-d)//3 - 1)
        values.append(total)
    return values


def describe(plan):
    i, branches = plan
    actions = []
    for j, finish in branches:
        if j == -1:
            actions.append('discard')
        else:
            actions.append(dict(read=WIRES[j], last=WIRES[3-i-j], buy_on=[
                y for y in (0, 1) if finish[y]]))
    return dict(first=WIRES[i], then_by_bit=actions)


def report():
    assert interval([1000, 20, 20, 20, 10, 10, 10]) == (0, 10)
    v, plans = optimize()
    b = len(v)-1
    assert replay(plans, observation(1)) == v
    assert replay(plans, observation(0))[-1] == DEN**(b//3)
    shifted = replay(plans, [999] + [0]*6 + [1])[-1]
    # Perfect dependence. Draw one word, then present it on every trial.
    repeated = 0
    for i, mass in enumerate(observation(1)):
        left = b
        while plans[left]:
            d, alarm = shot(plans[left], tuple(map(int, f'{i:03b}')))
            if alarm:
                break
            left -= d
        else:
            repeated += mass
    # Group adjacent identical decisions for an executable spending table.
    ranges = []
    for k in range(FULL, b+1):
        if plans[k] != plans[k-1]:
            ranges.append(dict(from_price=2*k, rule=describe(plans[k])))
    return dict(triple_only=fixed(1), full_parity=fixed(4), minimum_price=2*b,
                boundary=[dict(price=2*k, pass_at_threshold=v[k]/DEN**(k//3),
                               certified=ALPHA_DEN*v[k] <= DEN**(k//3)) for k in (b-1, b)],
                safe_pass=1, repeated_pass=repeated/DEN,
                shifted_pass=shifted/DEN**(b//3), policy=ranges)


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))

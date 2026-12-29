"""PRE-8275. Net payoffs relative to keeping unspent reserve. Exact fractions."""
from fractions import Fraction as F
from typing import NamedTuple

PRIOR, SENSE, TARGET = F(1, 5), F(1, 2), F(19, 20)
EXERCISE, GROSS = 4, 24


def probability(x):
    if type(x) not in (int, F) or not 0 <= x <= 1:
        raise ValueError("use an exact probability in [0,1]")


def count(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer")


class Score(NamedTuple):
    coverage: F
    success: F
    cost: F
    net: F


def score(n, p=PRIOR, s=SENSE, false=0):
    """First positive triggers exercise, including any false positives."""
    count(n)
    for x in p, s, false:
        probability(x)

    def branch(rate):
        hit = 1 - (1-rate)**n
        return hit, F(hit, rate) if rate else F(n)

    q, used = branch(s)
    alarm, wasted = branch(false)
    cost = p*(used + EXERCISE*q) + (1-p)*(wasted + EXERCISE*alarm)
    return Score(q, p*q, cost, GROSS*p*q - cost)


def reserve(target, s=SENSE):
    """Minimum units for conditional coverage. None denotes no finite budget."""
    probability(target)
    probability(s)
    if not target:
        return 0
    if not s or (target == 1 and s < 1):
        return None
    # An exact integer search avoids rounding a target at a threshold.
    low, high = 0, 1
    while (1-s)**high > 1-target:
        low, high = high, 2*high
    while high-low > 1:
        mid = (low+high)//2
        if (1-s)**mid > 1-target:
            low = mid
        else:
            high = mid
    return EXERCISE + high


def after_miss(p, s=SENSE):
    probability(p)
    probability(s)
    if p*s == 1:
        raise ValueError("zero-probability miss")
    return F(p*(1-s), 1-p*s)


def optimal(budget, p=PRIOR, s=SENSE):
    """No false positives. Stop on ties. Preserve exercise funds."""
    count(budget)
    probability(p)
    probability(s)
    n = 0
    while budget-n >= EXERCISE+1 and p*s*(GROSS-EXERCISE) > 1:
        n += 1
        if p*s == 1:
            break
        p = after_miss(p, s)
    return n


if __name__ == "__main__":
    for n in range(7):
        print("cap", n, "reserve", n+4 if n else 0, score(n))
    print("95% reserve", reserve(TARGET), "best cap", optimal(9))

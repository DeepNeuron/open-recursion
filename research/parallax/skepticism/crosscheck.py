"""Second implementation for the design table. Run python crosscheck.py.

Condition on the number of discordances, avoiding the loss-conditioned
recursion and floating point threshold locator used in design.py.
"""
from functools import lru_cache
from math import comb

from design import probability

N = 1600


@lru_cache(None)
def thresholds(discordant):
    # At fixed discordance the sum is monotone in positive switches.
    def first(target):
        left, right = 0, discordant+1
        while left < right:
            w = (left+right)//2
            # Common denominator 320^N. Construct terms from stake denominators.
            wealth = sum(((20*j+19)*(16//j))**w
                         * ((20*j-21)*(16//j))**(discordant-w)
                         * ((20*j-1)*(16//j))**(N-discordant) for j in (2, 4, 8, 16))
            if wealth >= 4*target*320**N:
                right = w
            else:
                left = w+1
        return left
    old = (discordant+200)//2
    return old, first(80), min(old, first(2000))


def exact(w, l):
    # Each independent draw has integer masses (w,l,100-w-l). Enumerate
    # every possible discordance count with exact integer tail recursion.
    total = [0, 0, 0]
    for d in range(N+1):
        counts = thresholds(d)
        if min(counts) > d:
            continue
        factor = comb(N, d) * (100-w-l)**(N-d)
        term = w**d
        tail = 0
        for i in range(d, min(counts)-1, -1):
            tail += term
            for j, k in enumerate(counts):
                if i == k:
                    total[j] += factor*tail
            term = term*i*l//((d-i+1)*w)
    return [v/100**N for v in total]


if __name__ == "__main__":
    for w, l in [(5, 0), (10, 5), (25, 20), (50, 45), (8, 0), (10, 0),
                 (15, 5), (30, 20), (50, 40), (15, 0)]:
        reference = exact(w, l)
        estimates = probability(w/100, l/100)
        for a, b in zip(reference, estimates.values(), strict=True):
            if abs(a-b) > 1e-9 * a:
                raise ArithmeticError((w, l, a, b))
        print(w, l, *reference, flush=True)

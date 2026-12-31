"""Partial refresh. No external packages. All statistical decisions use integers."""
from fractions import Fraction as F
from math import comb
import json

GRID = 10000  # one unit is 0.01 percentage point


def _nat(x):
    if type(x) is not int or x < 0:
        raise ValueError("expected a nonnegative integer")
    return x


def _floor_edge(lo, hi, increasing):
    """Last false integer before a monotone predicate first becomes true."""
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if increasing(mid):
            hi = mid
        else:
            lo = mid
    return lo


def row_lower(changes, stays):
    """Outward lower endpoint of a 97.5% time-uniform row interval."""
    n = _nat(changes) + _nat(stays)
    if changes == 0:
        return 0
    target = GRID**n
    scale = 40 * (n + 1) * comb(n, changes)

    def reaches(t):
        # Above the mode, treat the increasing side as already crossed.
        return t*n >= GRID*changes or (
            scale * t**changes * (GRID-t)**stays >= target)

    return _floor_edge(0, GRID, reaches)


def passive(bits):
    """95% confidence sequence for q, given a nonempty binary history.

    Endpoints are GRID ticks. None denotes an empty confidence set.
    """
    it = iter(bits)
    prev = next(it, None)
    if type(prev) is not int or prev not in (0, 1):
        raise ValueError("need an initial bit")
    counts = [[0, 0], [0, 0]]
    for bit in it:
        if type(bit) is not int or bit not in (0, 1):
            raise ValueError("invalid bit")
        counts[prev][prev ^ bit] += 1
        prev = bit
    lo = sum(row_lower(c, s) for s, c in counts)
    hi = min(GRID, 2*GRID - sum(row_lower(s, c) for s, c in counts))
    return None if lo > hi else (lo, hi)


def tail(n, k, x, total):
    """P[Binomial(n, x/total) >= k] as a numerator over total**n."""
    if k == 0:
        return total**n
    if x == 0:
        return 0
    if x == total:
        return total**n
    term = comb(n, k) * x**k * (total-x)**(n-k)
    result = term
    for i in range(k, n):
        term = term * (n-i) * x // ((i+1) * (total-x))
        result += term
    return result


def challenge_lower(d, n, k):
    """99% fixed-horizon lower bound in GRID ticks, or None if rejected.

    d writable states, n precommitted trials, k mismatches.
    """
    if _nat(d) < 2 or not _nat(n) or _nat(k) > n:
        raise ValueError("invalid challenge counts")
    if k == 0:
        return 0
    total = d * GRID
    target = total**n

    def reaches(t):
        return 100 * tail(n, k, (d-1)*t, total) >= target

    return _floor_edge(0, GRID, reaches) if reaches(GRID) else None


def shots(lower):
    """First n with (1 - lower/250)^n <= 4%, lower expressed in ticks."""
    if lower is None or _nat(lower) == 0:
        return None
    if lower > GRID:
        raise ValueError("invalid lower bound")
    # Use directed fixed-point bounds. Fall back to exact powers if close.
    total = 250 * GRID
    num = total - lower

    def enough(n):
        scale = 10**32
        def power(up):
            def mul(x, y):
                return (x*y + (scale-1 if up else 0)) // scale
            base, result, m = num * scale // total, scale, n
            while m:
                if m % 2:
                    result = mul(result, base)
                base = mul(base, base)
                m //= 2
            return result
        if 25 * power(True) <= scale:
            return True
        if 25 * power(False) > scale:
            return False
        return 25*num**n <= total**n

    hi = 1
    while not enough(hi):
        hi *= 2
    return 1 + _floor_edge(0, hi, enough)


def plan(d, n, k):
    bound = challenge_lower(d, n, k)
    return {"states": d, "trials": n, "mismatches": k,
            "estimate": str(F(k*d, n*(d-1))),
            "lower_ticks": bound, "parity_shots": shots(bound)}


def report():
    examples = [plan(d, 256, 128*(d-1)//d) for d in (2, 4, 8)]
    row = examples[-1]
    miss = 1 - F(row["lower_ticks"], 250*GRID)
    n = row["parity_shots"]
    return {
        "ticks_per_unit": GRID,
        "illustrative_counts_at_half_refresh": examples,
        "risk_at_lower": float(miss**n),
        "risk_one_fewer": float(miss**(n-1)),
        "risk_748_at_half_from_even": float(F(499, 500)**748),
        "passive_256_zeros": passive([0]*256),
        "passive_same_marginal_clustered": passive(([0]*98 + [1]*2)*100 + [0]),
        "passive_same_marginal_spread": passive(([0]*49 + [1])*200 + [0]),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))

"""Finite panel bounds for PARALLAX V. No collection or live model access."""
import argparse
import json
from fractions import Fraction
from math import comb


def _check(n, m, d, c):
    if not all(type(i) is int for i in (n, m, d, c)):
        raise ValueError("integer counts required")
    if not (0 <= d <= m <= n and 0 <= c <= m):
        raise ValueError("require 0 <= reported changes <= matched <= N and 0 <= errors <= matched")


def interval(n, m, d, c=0):
    """Sharp deterministic bounds given unrestricted unseen flags."""
    _check(n, m, d, c)
    return max(0, d - c), n - m + min(m, d + c)


def tail_count(n, m, k, x):
    """Count size-m subsets of N with at most x hits among K marked positions."""
    return sum(comb(k, j) * comb(n-k, m-j)
               for j in range(max(0, m-(n-k)), min(k, m, x)+1))


def upper(n, m, d, c=0, *, alpha):
    """One-sided confidence limit. Requires uniform sampling AFTER both panels freeze."""
    _check(n, m, d, c)
    if not isinstance(alpha, Fraction) or not 0 < alpha < 1:
        raise ValueError("alpha must be an exact fraction strictly between zero and one")
    # Marking one more position can only increase the hits in each fixed subset.
    # Thus the lower tail is nonincreasing in k. Zero is always retained.
    limit = alpha.numerator * comb(n, m)
    lo, hi = 0, n+1
    while hi-lo > 1:
        k = (lo+hi)//2
        if tail_count(n, m, k, min(m, d+c)) * alpha.denominator > limit:
            lo = k
        else:
            hi = k
    return lo


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("N", "matched", "reported_changes", "max_errors"):
        p.add_argument(field, type=int)
    p.add_argument("--frozen-uniform-alpha", type=Fraction, metavar="P/Q",
                   help="Only for a fixed panel and predeclared uniform sample without replacement")
    a = p.parse_args()
    data = a.N, a.matched, a.reported_changes, a.max_errors
    try:
        result = {"deterministic_K": interval(*data)}
        if a.frozen_uniform_alpha is not None:
            alpha = a.frozen_uniform_alpha
            result.update(alpha=str(alpha), confidence_upper=upper(*data, alpha=alpha),
                          target="frozen panel only, one fixed uniform draw")
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result))

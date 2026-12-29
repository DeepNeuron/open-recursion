"""Exhaustive completion and physical subset enumeration, independent of the formulas."""
from fractions import Fraction
from itertools import combinations
import json
from math import comb
import sys
if __package__:
    from .bounds import interval, tail_count, upper
else:
    from bounds import interval, tail_count, upper


def require(condition, witness):
    if not condition:
        raise AssertionError(witness)


def records():
    for n in range(9):
        for code in range(3**n):
            # Little-endian ternary. 0 missing, 1 agreement, 2 change.
            digits = [(code // 3**i) % 3 for i in range(n)]
            seen = sum(1 << i for i, x in enumerate(digits) if x)
            reported = sum(1 << i for i, x in enumerate(digits) if x == 2)
            m, d = seen.bit_count(), reported.bit_count()
            masks = [0] * (m+1)
            for truth in range(1 << n):
                cost = ((truth ^ reported) & seen).bit_count()
                masks[cost] |= 1 << truth.bit_count()
            attainable = 0
            for c, mask in enumerate(masks):
                attainable |= mask
                lo, hi = interval(n, m, d, c)
                require(attainable == sum(1 << i for i in range(lo, hi+1)),
                        (n, code, c, attainable))
                yield n, code, c, m, d, attainable


def sampling():
    for n in range(1, 11):
        for m in range(n+1):
            draws = list(combinations(range(n), m))
            require(len(draws) == comb(n, m), (n, m))
            totals = []
            for k in range(n+1):
                hits = [sum(i < k for i in draw) for draw in draws]
                totals.append(hits)
                for x in range(m+1):
                    actual = sum(t <= x for t in hits)
                    require(actual == tail_count(n, m, k, x), (n, m, k, x, actual))
                    yield 'tail', n, m, k, x, actual
            for q in (20, 4):
                for c in range(m+1):
                    limits = []
                    for d in range(m+1):
                        # Enumerate all candidate populations and all subsets directly.
                        cap = max(k for k, hits in enumerate(totals)
                                  if q * sum(t <= d+c for t in hits) > len(draws))
                        require(cap == upper(n, m, d, c, alpha=Fraction(1, q)),
                                (n, m, q, c, d, cap))
                        limits.append(cap)
                        yield 'upper', n, m, q, c, d, cap
                    for k, hits in enumerate(totals):
                        misses = sum(any(limits[d] < k for d in range(m+1) if abs(t-d) <= c)
                                     for t in hits)
                        require(misses == sum(limits[max(0, t-c)] < k for t in hits),
                                (n, m, q, c, k, misses))
                        require(q * misses <= len(draws), (n, m, q, c, k, misses))
                        yield 'risk', n, m, q, c, k, misses, len(draws)


def controls():
    # Every selection sees five agreements, but exactly its complement changes.
    draws = list(combinations(range(10), 5))
    masks = [sum(1 << i for i in draw) for draw in draws]
    level = Fraction(1, 20)
    cap = upper(10, 5, 0, alpha=level)
    def misses(truth):
        return sum(upper(10, 5, (s & truth(s)).bit_count(), alpha=level)
                   < truth(s).bit_count() for s in masks)
    fixed = misses(lambda s: 31)
    adaptive = misses(lambda s: 1023 ^ s)
    require(fixed == 1 and adaptive == len(draws) and cap < 5, (fixed, adaptive, cap))
    require(interval(5, 5, 0, 0)[1] < 1 <= interval(5, 5, 0, 1)[1], 'bad anchor')
    # Two marginally balanced responses can agree everywhere or disagree everywhere.
    changes = sorted({(a ^ b).bit_count() for a in (1, 2) for b in (1, 2)})
    require(changes == [0, 2], changes)
    return dict(N=10, matched=5, K=5, alpha='1/20', draws=len(draws),
                fixed_misses=fixed, selection_dependent_misses=adaptive,
                upper_at_zero=cap, equal_marginal_example=changes)


def summary():
    counts = dict(records=0, tail=0, upper=0, risk=0)
    for _ in records():
        counts['records'] += 1
    for row in sampling():
        counts[row[0]] += 1
    return dict(rows=counts, controls=controls())


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print(json.dumps(summary(), indent=2, sort_keys=True))
    else:
        for row in {'records': records, 'sampling': sampling}[sys.argv[1]]():
            print(*row)

"""PARALLAX VI. Exhaustive comparison by direct policy search and ordinal tests."""
from collections import Counter
from itertools import product
import json
import sys

A = range(3)
POLICIES = list(product(A, repeat=3))
# Codes 1..4 stand for 00, 01, 10, 11. Lower is preferable.
LOSSES = [None, (0, 0), (0, 1), (1, 0), (1, 1)]
# Every monotone Boolean test on the binary square (including constants).
TESTS = [f for f in product(range(2), repeat=4)
         if f[0] <= f[1] <= f[3] and f[0] <= f[2] <= f[3]]


def judge(menu):
    allowed = {i for i, v in enumerate(menu) if v}
    front = set(allowed)
    least = set(allowed)
    for i, j in product(allowed, repeat=2):
        x, y = LOSSES[menu[i]], LOSSES[menu[j]]
        if x != y and all(b <= a for a, b in zip(x, y)):
            front.discard(i)
        if any(f[menu[i]-1] > f[menu[j]-1] for f in TESTS):
            least.discard(i)
    return allowed, front, least


def menus():
    judgments = [judge(m) for m in product(range(5), repeat=3)]
    for i, a in enumerate(judgments):
        for j, b in enumerate(judgments):
            yield i, j, *(sum(1 << x for x in s & t) for s, t in zip(a, b))


def direct_counts(reports):
    # Enumerate every policy, including actions on unreachable reports.
    # Each world must allow every action emitted on any of its possible labels.
    options = [tuple(i for i in A if r & (1 << i)) for r in reports]
    for policy in POLICIES:
        yield tuple(sum(1 << a for a in {policy[i] for i in obs}) for obs in options)


def channels():
    for r in product(range(1, 8), repeat=3):
        requirements = list(direct_counts(r))
        for a, b, c in product(range(8), repeat=3):
            count = sum((x & a) == x and (y & b) == y and (z & c) == z
                        for x, y, z in requirements)
            yield *r, a, b, c, count


def summary():
    hist = {name: [0, 0, 0] for name in ('permitted', 'undominated', 'optimal')}
    for _, _, *masks in menus():
        e, f, g = masks
        if g & ~f or f & ~e:
            raise AssertionError(masks)
        for h, mask in zip(hist.values(), masks):
            h[min(2, mask.bit_count())] += 1
    kinds = Counter()
    hidden = violations = 0
    for x, y, z, a, b, c, count in channels():
        constant = a & b & c
        if constant and not count:
            raise AssertionError((a, b, c, x, y, z))
        kinds['constant' if constant else 'conditional_only' if count else 'impossible'] += 1
        if x == y == z == 7:
            violations += count != constant.bit_count()**3
            hidden += int(bool(a & b and a & c and b & c and not constant))
    return dict(menus=hist, channels=dict(kinds), pairwise_traps=hidden,
                unrestricted_count_mismatches=violations)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print(json.dumps(summary(), sort_keys=True, indent=2))
    else:
        for row in {'menus': menus, 'channels': channels}[sys.argv[1]]():
            print(*row)

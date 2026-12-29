"""PRE-3523. All energies are integers in units of 1/256."""
from collections import Counter
from itertools import product
import json


def permutation(order):
    return tuple(sum(((x >> j) & 1) << i for i, j in enumerate(order)) for x in range(16))


ID = tuple(range(16))
ROOT = permutation((1, 0, 3, 2))
BOTH = permutation((2, 3, 0, 1))
ALL = tuple(ROOT[BOTH[x]] for x in ID)
FIRST = permutation((2, 1, 0, 3))
SECOND = permutation((0, 3, 2, 1))
SWAP = permutation((0, 1, 3, 2))
CASES = ((0, (ID, ROOT)), (0, (ID, ROOT, BOTH, ALL)), (1, (ID, BOTH)))


def energy(f, perm):
    return 16*sum(v != f[j] for v, j in zip(f, perm))


def stats(f):
    total = sum(f)
    e = 256-total**2
    # Conditional expectation over the signs outside the current winners.
    # The low one or two bits are precisely the winning data at the cut.
    g = [n*sum(sum(f[j::n])**2 for j in range(n))-total**2 for n in (2, 4)]
    root = energy(f, ROOT)
    children = energy(f, FIRST)+energy(f, SECOND)
    return e, g, (root, root+children, children), energy(f, SWAP), energy(f, tuple(i ^ 3 for i in ID))


def orbit_cost(f, group):
    # E ||f - orbit mean||^2 = half the mean squared pair difference.
    return 2*sum(energy(f, p) for p in group)//len(group)


def check(e, g, w, size):
    assert 0 <= w <= e and 0 <= g <= e
    a, b = e-w, (size-1)*w
    gap = size*g-a-b
    if gap < 0:
        return False
    assert gap*gap <= 4*a*b
    return gap*gap == 4*a*b


def run():
    counts = [dict(tight=0, tight_asymmetric=0, uncharged_fails=0,
                   uncharged_fails_asymmetric=0, fully_localized=0,
                   uncharged_ties=0, switch_budget_ties=0) for _ in CASES]
    loss = Counter()
    positive = asymmetric = nonconstant = 0
    for f in product((-1, 1), repeat=16):
        e, g, budget, error, loop = stats(f)
        if e == 0:
            continue
        nonconstant += 1
        loss[error] += 1
        asymmetric += int(error > 0)
        positive += int(loop > 0)
        for i, (cut, group) in enumerate(CASES):
            size = len(group)
            w = orbit_cost(f, group)
            assert w <= budget[i]
            tight = check(e, g[cut], w, size)
            fail = size*g[cut] > e
            row = counts[i]
            row['tight'] += tight
            row['tight_asymmetric'] += int(tight and error > 0)
            row['uncharged_fails'] += fail
            row['uncharged_fails_asymmetric'] += int(fail and error > 0)
            row['fully_localized'] += int(g[cut] == e)
            row['uncharged_ties'] += int(size*g[cut] == e)
            row['switch_budget_ties'] += int(w == budget[i])
    return dict(tables=65536, nonconstant=nonconstant, asymmetric=asymmetric,
                positive_loop=positive, projection_error_units_256={str(z): loss[z] for z in sorted(loss)},
                cases=[dict(cut=cut, L=len(group), **row)
                       for (cut, group), row in zip(CASES, counts, strict=True)])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    print(json.dumps(run(), indent=2))

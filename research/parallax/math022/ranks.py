"""PRE-3522. Integer derivative energies in units of 1/128."""
from fractions import Fraction
from itertools import product
import json


def roles(x):
    # Bits 0,1,2 are the switches. Leaves occupy bits 3 through 6.
    b, l, r = x & 1, (x >> 1) & 1, (x >> 2) & 1
    w = (3+l, 5+r)
    z = (4-l, 6-r)
    return w[b], w[1-b], z[b], z[1-b]


ROLES = [roles(x) for x in range(128)]


def digit(x, i):
    return (x >> i) & 1


def index(x):
    a, b, c, d = ROLES[x]
    return 6*digit(x, a)+3*digit(x, b)+digit(x, c)+digit(x, d)


def energies(f):
    def score(masks):
        return sum(v != f[x ^ m] for x, (v, m) in enumerate(zip(f, masks, strict=True)))
    controls = [score([1 << i]*128) for i in range(3)]
    by_role = [score(1 << row[j] for row in ROLES) for j in range(4)]
    loop = score((1 << a) | (1 << b) for a, b, _, _ in ROLES)
    return controls, by_role, loop


def compare(x, y, z):
    # Compare sqrt(x) with sqrt(y)+sqrt(z), preserving the sign
    # of x-y-z before squaring. Return whether equality holds.
    gap = x-y-z
    if gap < 0:
        return False
    assert gap*gap <= 4*y*z
    return gap*gap == 4*y*z


def degree(f):
    row = list(f)
    for j in range(7):
        step = 1 << j
        for i in range(128):
            if i & step:
                a, b = row[i-step], row[i]
                row[i-step], row[i] = a+b, a-b
    return max(i.bit_count() for i, v in enumerate(row) if v)


def attack(modulate):
    idx = list(map(index, range(128)))
    root = child = visible = passed = ties = 0
    best = None
    for signs in product((-1, 1), repeat=12):
        f = [signs[j]*(-1 if modulate and x & 2 else 1) for x, j in enumerate(idx)]
        ctrl, (w, a, u, v), loop = energies(f)
        assert u == v and loop <= w+a
        root += compare(w, a, 4*ctrl[0])
        child += compare(a, v, 8*max(ctrl))
        visible += int(loop > 0)
        d = degree(f)
        if loop >= 16:
            passed += 1
            maximum = max(sum(f[x] != f[x ^ (1 << j)] for x in range(128))
                          for j in range(7))
            var = 1-Fraction(sum(f), 128)**2
            ratio = d*d*Fraction(maximum, 128)/var**2
            if best is None or ratio < best:
                best, ties = ratio, 0
            ties += int(ratio == best)
    return dict(modulate=modulate, tables=4096, visible=visible, qualified=passed,
                min_ratio=str(best), minimizers=ties, root_tight=root, child_tight=child)


def run():
    outside = []
    for rule in product((0, 1), repeat=2):
        f = []
        for x in range(128):
            side = rule[x & 1]
            i = 4+2*side-digit(x, 1+side)
            f.append(1-2*digit(x, i))
        _, (_, _, u, v), _ = energies(f)
        outside.append(dict(side_by_root=rule, sampled=str(Fraction(v, 128)),
                            average=str(Fraction(u+v, 256)), equal=u == v))
    return dict(panels=[attack(False), attack(True)], outside=outside)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), indent=2))

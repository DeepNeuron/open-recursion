"""Reference-agent inverse, with exact and one-exception transport."""
from argparse import ArgumentParser
from itertools import product
import json

# Index a case by 2*A+B, so cells are 00,01,10,11.
def bits(table):
    if not isinstance(table, str) or len(table) != 4 or set(table) - set('01'):
        raise ValueError('Expected a four-bit table in order 00,01,10,11')
    return tuple(map(int, table))


def mixed(t):
    return t[0] - t[1] - t[2] + t[3]


def total(t, n, a, b, x):
    return n*t[0] + a*(t[2]-t[0]) + b*(t[1]-t[0]) + x*mixed(t)


def gain_map(c, f):
    return tuple((1-i)*j for i, j in zip(c, f, strict=True))


def predict(n, a, b, c, f, joint=None, exception=False):
    """All feasible triples (exposed, control, gains), without case enumeration."""
    if any(type(i) is not int for i in (n, a, b)) or not (0 <= a <= n and 0 <= b <= n):
        raise ValueError('Invalid size or margins')
    lo, hi = max(0, a+b-n), min(a, b)
    if joint is not None:
        if type(joint) is not int or not lo <= joint <= hi:
            raise ValueError('Joint count incompatible with margins')
        lo = hi = joint
    ct, ft = bits(c), bits(f)
    gt = gain_map(ct, ft)
    feasible = set()
    for x in range(lo, hi+1):
        e, base, gain = (total(t, n, a, b, x) for t in (ft, ct, gt))
        feasible.add((e, base, gain))
        if exception:
            for i, mass in enumerate((n-a-b+x, b-x, a-x, x)):
                if mass == 0:
                    continue
                for u, v in product((0, 1), repeat=2):
                    feasible.add((e-ft[i]+v, base-ct[i]+u, gain-gt[i]+(1-u)*v))
    return feasible


def identified(n, a, b, f, target, joint=None):
    """Exact-transport criterion, conditional on a feasible readout."""
    return (joint is not None or max(0, a+b-n) == min(a, b)
            or mixed(f) != 0 or mixed(target) == 0)


def solve(n, a, b, exposed, c, f, joint=None, exception=False):
    if type(exposed) is not int or not 0 <= exposed <= n:
        raise ValueError('Invalid exposed count')
    pairs = sorted((v, g) for e, v, g in predict(n, a, b, c, f, joint, exception)
                   if e == exposed)
    if not pairs:
        raise ValueError('No compatible world under the selected assumptions')
    return [dict(control=v, net=exposed-v, gains=g, losses=v-exposed+g,
                 retained=exposed-g, neither=n-v-g) for v, g in pairs]


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    for key in ('n', 'a', 'b', 'exposed'):
        p.add_argument(key, type=int)
    p.add_argument('c', help='control table in order 00,01,10,11')
    p.add_argument('f', help='exposed table in the same order')
    p.add_argument('--joint', type=int)
    p.add_argument('--exception', action='store_true')
    args = p.parse_args()
    try:
        print(json.dumps(solve(**vars(args)), indent=2))
    except ValueError as err:
        p.error(str(err))

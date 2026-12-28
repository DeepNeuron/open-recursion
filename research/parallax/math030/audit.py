"""Exact conditional sign-character replay for the 441-block problem."""
from fractions import Fraction as Q
from functools import cache
from math import comb, factorial, lcm, prod
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
N = 441
SCALE = 10**48


def profiles(h):
    for a in range(h+1):
        for b in range(h-a+1):
            for c in range(h-a-b+1):
                d = h-a-b-c
                if 6*h+b+2*c+3*d <= 80:
                    yield (a, b, c, d)


def cost(a):
    return a[1]+2*a[2]+3*a[3]


HIGH = list(profiles(11))+list(profiles(13))
LOW = [a for h in (1, 3, 5, 7, 9) for a in profiles(h)]
FALL = prod(range(431, 442))


def environment(a, n):
    """Sums of flag characters, grouped by multiplicities on unused sites."""
    m = 3*(N-sum(a))
    j = (80-6*sum(a)-cost(a))//4
    if j == 0:
        return (1,)
    t = [x-y for x, y in zip(n, a)]
    r = m-2*cost(t)
    if j == 1:
        return 1, r
    d = 4*(t[0]+t[3])-sum(t)
    two = (r*r-m)//2-d
    if j == 2:
        return 1, r, d, two
    assert j == 3
    e = t[0]-t[1]+t[2]-t[3]
    pair = r*d-2*r-3*e
    three = (r**3-(3*m-2)*r)//6-e-pair
    return 1, r, d, two, e, pair, three


def target(a):
    if sum(a) != 11 or cost(a) < 3:
        return Q(0)
    return Q(FALL*3**(a[1]+a[2]), 1024*8**11*prod(factorial(r) for r in a))


@cache
def char(n, x, d):
    assert abs(x) <= n and (n-x) % 2 == 0
    return sum((-1)**i*comb((n-x)//2, i)*comb((n+x)//2, d-i) for i in range(d+1))


@cache
def direct(n, nodes):
    assert len(nodes) == len(set(nodes)) and nodes
    z = [prod(x-y for y in nodes if x != y) for x in nodes]
    common = lcm(*z)
    weights = [common//v for v in z]
    return tuple(sum(w*char(n, x, d) for w, x in zip(weights, nodes)) for d in range(14)), sum(map(abs, weights))


def evaluate(data):
    counts, flips, axes, grids, measurements = data
    assert len(counts) == 4 and min(counts) >= 0 and sum(counts) == N
    assert 0 <= flips < 16 and sorted(sum(axes, [])) == list(range(4)) and all(axes)
    sizes = [sum(counts[i] for i in g) for g in axes]
    assert len(axes) == len(grids)+2*bool(measurements)
    fs = [direct(n, tuple(xs)) for n, xs in zip(sizes, grids)]
    den = prod(u for _, u in fs)
    if measurements:
        den *= sum(abs(w) for x, y, w in measurements)
        assert den > 0

    @cache
    def joint(r, s):
        return sum(w*char(sizes[-2], x, r)*char(sizes[-1], y, s) for x, y, w in measurements)

    def gain(a):
        number = prod(comb(n, r) for n, r in zip(counts, a))
        if not number:
            return Q(0)
        b = [sum(a[i] for i in g) for g in axes]
        for (vals, _), r in zip(fs, b):
            number *= vals[r]
            if not number:
                return Q(0)
        if measurements:
            number *= joint(*b[-2:])
        if sum(r for i, r in enumerate(a) if flips >> i & 1) % 2:
            number = -number
        return Q(number, den*prod(comb(n, r) for n, r in zip(sizes, b)))

    return [gain(a) for a in HIGH], sum(abs(gain(a)) for a in LOW)


def rows():
    for path in sorted((HERE/'rules').glob('*.jsonl')):
        for line in path.read_text().splitlines():
            yield json.loads(line)


def verify(records):
    norm = leakage = Q(0)
    residual = {(a, j): -target(a) if j == 0 else Q(0)
                for a in HIGH for j in range(len(environment(a, a)))}
    count = 0
    for w, *data in records:
        gain, error = evaluate(data)
        weight = Q(w, SCALE)
        norm += abs(weight)
        leakage += abs(weight)*error
        for a, response in zip(HIGH, gain):
            if response:
                for j, v in enumerate(environment(a, data[0])):
                    residual[a, j] += weight*response*v
        count += 1
    miss = sum(map(abs, residual.values()))
    assert count == 269 and len(residual) == 269
    assert norm < Q(509, 1000)
    assert leakage+miss < Q(1, 10**18)
    return norm, leakage, miss


def run():
    from importlib.util import module_from_spec, spec_from_file_location
    spec = spec_from_file_location('joint', HERE.parent/'math029/audit.py')
    joint = module_from_spec(spec)
    spec.loader.exec_module(joint)
    need = joint.old.threshold()
    light = joint.light()
    norm, leakage, miss = verify(rows())
    assert norm+leakage+miss+light < Q(510, 1000) < Q(524, 1000) < need
    for name, value in [('cost', norm), ('lower-order leakage', leakage),
                        ('high-order residual', miss), ('light profiles', light),
                        ('upper bound', norm+leakage+miss+light), ('required', need)]:
        print(f'{name} {float(value):.12g}')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    run()

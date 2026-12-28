"""Exact checks for the relay, monotone layer rules and phase bounds."""
from fractions import Fraction as Q
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from math import comb, prod
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
N = 441
XS = range(1, N+1, 2)
ROOTS = {
    13: [181, 183, 327, 329, 419, 421],
    33: [83, 85, 157, 159, 227, 229, 291, 293, 345, 347, 389, 391, 419, 421, 437, 439],
    35: [79, 81, 149, 151, 215, 217, 277, 279, 331, 333, 375, 377, 409, 411, 431, 433, 441],
}
BIASES = {int(j): rows for j, rows in json.loads((ROOT/'biases.json').read_text()).items()}


def load(name, path):
    spec = spec_from_file_location(name, ROOT.parent/path)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


wave = load('floor36', 'math026/floor.py')
B = wave.mean(lambda s: s*wave.wave_num(s))/(2*N)**21


def solve(matrix, rhs):
    a = [list(map(Q, r))+[Q(b)] for r, b in zip(matrix, rhs, strict=True)]
    assert all(len(r) == len(a)+1 for r in a)
    for j in range(len(a)):
        k = next(i for i in range(j, len(a)) if a[i][j])
        a[j], a[k] = a[k], a[j]
        a[j] = [v/a[j][j] for v in a[j]]
        for i, row in enumerate(a):
            if i != j:
                a[i] = [v-row[j]*w for v, w in zip(row, a[j])]
    return [r[-1] for r in a]


@cache
def phi(j, x):
    # Direct binomial expansion of the normalized character.
    p = (N+x)//2
    return Q(2**(j-1)*sum((-1)**i*comb(N-p, i)*comb(p, j-i)
                          for i in range(j+1)), comb(N, j))


def contacts(d):
    if d == 9:
        return [[77],[-221],[337],[-415],[441]]
    if d == 11:
        return [[65], [305], [433], [-193], [431, -433],
                [65, -193, 305, -381, 433, -441]]
    return [[441]]+[[x-2, -x] for x in ROOTS[d]]


def row(d, j):
    return [sum(phi(j, x) for x in group) for group in contacts(d)]


def dual(d):
    return solve([row(d, j) for j in range(1, d+1, 2)], [1]+[0]*(d//2))


def gain(d, j, c):
    return abs(sum(a*b for a, b in zip(c, row(d, j))))


def witness(d):
    if d == 11:
        # Unit contacts and one zero drop, with the exact prescribed alignment.
        w = solve([[phi(j, x) for j in range(1, 12, 2)] for x in [65,305,433,-193,431]]
                  + [[1,0,0,0,0,0]], [1]*5+[B])
        p = [sum(c*phi(2*i+1, x) for i,c in enumerate(w)) for x in XS]
    else:
        # Forward differences are even polynomials about the step midpoints.
        values = []
        s = 0
        for x in XS:
            s += (1 if x == 1 else 2)*prod((z-1)**2-(x-1)**2 for z in ROOTS[d])
            values.append(s)
        p = [Q(v, s) for v in values]
    assert max(map(abs, p)) <= 1
    b = wave.mean(lambda s: s*p[(s-1)//2])
    drop = 2*sum(max(0, a-y) for a,y in zip([0]+p,p))
    if d in (11,35):
        # The monotone witness must be scaled down to exactly the same band.
        row = [y*B/b for y in p]
        full = [-y for y in reversed(row)]+row
        variance = wave.mean(lambda s: row[(s-1)//2]**2)
        influence = sum(comb(N-1,i)*(full[i+1]-full[i])**2 for i in range(N))/2**(N+2)
        ratio = (9*d)**2 * influence/variance**2
        lo = {11:5761152, 35:58984123}[d]
        assert lo < ratio*100000 < lo+1
        print('Physical degree and ratio',9*d,float(ratio))
    return b, drop


def layers():
    assert Q(9269229, 10**6) < B < Q(9269230, 10**6)
    cs = dual(9)
    assert min(cs)>0 and Q(8217916,10**6)<sum(cs)<Q(8217917,10**6)
    w = solve([[phi(j,x) for j in range(1,10,2)] for x, in contacts(9)], [1]*5)
    assert w[0]==sum(cs) and w[-1]
    assert max(abs(sum(c*phi(2*i+1,x) for i,c in enumerate(w))) for x in XS) == 1
    print('Sign-only degree 81',float(sum(cs)))
    for d in (13,33,35):
        c = dual(d)
        assert min(c) > 0 and witness(d) == (c[0], 0)
        print('Monotone', d, float(c[0]))
    assert dual(13)[0] < Q(460131, 100000)
    assert dual(35)[0] > B
    c = dual(33)
    assert c[0] < Q(9215273, 10**6)
    assert all(gain(33, j, c)<g for j,g in [(35,1808),(37,66967),(39,1342234)])
    assert c[0]+1808*Q(25,10**6)+66967*Q(1,10**12)+1342234*Q(1,10**20) < B
    c = dual(11)
    assert min(c)>0 and c[4] < c[5]
    g = gain(11, 13, c)
    low = 2*(B-sum(c[:4])-g*Q(8,10**8))/c[5]
    b, high = witness(11)
    assert b == B and Q(702925,10**5)<low<=high<Q(702927,10**5)
    print('Downward variation', float(low), float(high))


def lagrange(xs, x):
    return prod(y/(y-x) for y in xs if y != x)


def envelope(j, k, a, step):
    slack = 239-6*j-k
    assert slack >= 0 and step > 0
    xs = [Q(a+step*i, 100) for i in range(slack//4+1)]
    assert 0 < min(xs) <= max(xs) < 1
    assert all(sum(lagrange(xs,x)*x**i for x in xs) == int(i==0)
               for i in range(len(xs)))
    return sum(abs(lagrange(xs,x))/(1+x)**(3*j-k)/(1-x)**k for x in xs)


def phases():
    for h, cap in enumerate([1,100,5000]):
        rs = [Q(1),Q(97,100),Q(92,100)][:h+1]
        xs = [r*r for r in rs]
        assert sum(abs(lagrange(xs,r*r))/r**39 for r in rs) <= cap
    for j, limit in [(35,Q(25,10**6)),(37,Q(1,10**12)),(39,Q(1,10**20))]:
        rows = BIASES[j]
        assert len(rows)==240-6*j
        total, tail = Q(0), Q(0)
        for k, (a,step) in enumerate(rows):
            value = envelope(j,k,a,step)
            if j == 35 and k >= 26:
                assert a == 45
                tail += value**2
            else:
                total += value*[1,100,5000][(239-6*j-k)//12]
        assert total < limit and tail < (limit-total)**2
        print('Phase', j, 'separate', float(total), 'joint', float(tail)**0.5)


def update(m, b, gate):
    # Integrate over old state and fresh sign independently.
    mu = align = 0
    for h in [-1,1]:
        for x in [-1,1]:
            y = gate[(h+1)+(x+1)//2]
            mu += y*(1+h*m)
            align += y*(h*b+x*(1+h*m))
    return Q(mu,4), Q(align,4)


def relay():
    p = load('moving36','math035/audit.py')
    p.relay(*p.patch())
    assert len(p.PATH) == 9
    # At each step keep only the endpoints of the interval of scores per mean.
    from itertools import product
    states = {(Q(-1),Q(0))}
    for i in range(1,10):
        nxt = {}
        for gate in product([-1,1], repeat=4):
            for m,b in states:
                u,v = update(m,b,gate)
                nxt.setdefault(u, []).append(v)
        states = {(m, v) for m, values in nxt.items() for v in (min(values),max(values))}
        assert max(b for _, b in states) == Q(4,3)*(1-Q(1,4**((i+1)//2)))
    print('Nine-input one-bit maximum', max(b for _,b in states))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    relay()
    layers()
    phases()

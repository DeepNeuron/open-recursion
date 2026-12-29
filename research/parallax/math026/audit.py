"""Exact arithmetic for PRE-3526. Input sums U, V and T are unnormalized."""
from fractions import Fraction as Q
from functools import cache
from math import comb, lcm
from pathlib import Path
import json

N = 441
HERE = Path(__file__).resolve().parent
UNIT = 10**8
A = Q(717489279500469609785855639286984203836335563803753019,
      34135823067412405261341512451566463326809746506282585241)
LOW, HIGH = (1, 0, 0), (0, 1, 0)


@cache
def moment(n, i, j, k):
    """2^(i+j+k) times the joint moment for n independent four-state blocks."""
    if (i | j) & 1:
        return 0
    if not (i or j or k):
        return 1
    if n == 0:
        return 0
    if j and not i:
        return (-1)**k * moment(n, j, i, k)
    if not i:  # Only T remains, a sum of n fair signs.
        return n * sum(comb(k-1, c-1)*2**c*moment(n-1, 0, 0, k-c)
                       for c in range(2, k+1, 2))
    # Distinguish the first U factor. Its site cannot occur in V.
    return n * sum(comb(i-1, a-1)*comb(k, c)*2**(a+c-1)
                   * moment(n-1, i-a, j, k-c)
                   for a in range(2, i+1, 2) for c in range(k+1))


def avg(n, i, j, k):
    return Q(moment(n, i, j, k), 2**(i+j+k))


def degree(term):
    i, j, k = term
    return 7*i+9*j+12*k


def raw(path):
    terms = {}
    for line in Path(path).read_text().splitlines():
        i, j, k, c = map(int, line.split())
        key = i, j, k
        assert key not in terms and min(key) >= 0 and (i+j) % 2 == 1 and k <= 2
        terms[key] = Q(c, UNIT*N**(i+j+k))
    return terms


def slopes(terms):
    return tuple(2*sum(c*avg(N, i+r, j+1-r, k)
                       for (i, j, k), c in terms.items())/N for r in (1, 0))


def repair(terms):
    p = terms.copy()
    for key, old in zip((LOW, HIGH), slopes(terms)):
        p[key] = p.get(key, 0)+A-old
    assert slopes(p) == (A, A)
    den = lcm(*(v.denominator for v in p.values()))
    return {key: int(v*den) for key, v in p.items() if v}, den


def value(p, u, v, t):
    return sum(c*u**i*v**j*t**k for (i, j, k), c in p.items())


def bounded(a, b, c, lo, hi, d):
    """Prove |a t^2 + b t + c| <= d over the whole real interval."""
    assert lo <= hi and d >= 0
    if max(abs((a*lo+b)*lo+c), abs((a*hi+b)*hi+c)) > d:
        return False
    if a and (2*a*lo+b)*(2*a*hi+b) < 0:
        return abs(4*a*c-b*b) <= 4*abs(a)*d
    return True


@cache
def reference(x):
    # Numerator of sin(21 arcsin(x/882)), over 882^21.
    return sum((-1)**j*comb(21, 2*j+1)*x**(2*j+1)
               *((2*N)**2-x*x)**(10-j) for j in range(11))


def check_box(p, den, signed=False):
    peak = 0
    aligned = den
    states = 0
    # Odd in (u,v). Represent the half with u+v > 0.
    count = 0
    for u in range(-(N//2), N+1):
        coeff = [[0]*14 for _ in range(3)]
        for (i, j, k), c in p.items():
            coeff[k][j] += c*u**i
        start = max(1-u, abs(u)-N)
        for v in range(start, N-abs(u)+1, 2):
            lo, hi = 2*abs(u)-N, N-2*abs(v)
            assert (u+v) % 2 == 1 and (hi-lo) % 4 == 0
            r = []
            for col in coeff:
                z = 0
                for x in reversed(col):
                    z = z*v+x
                r.append(z)
            assert bounded(*reversed(r), lo, hi, den), (u, v)
            c, b, a = r
            s = reference(u+v)
            assert s
            sign = 1 if s > 0 else -1
            if signed:
                assert bounded(2*a, 2*b, 2*c-sign*den, lo, hi, den-1), (u, v)
            # Exact discrete extrema on the step-four count lattice.
            points = [lo, hi]
            if a:
                x = lo+4*((-b-2*a*lo)//(8*a))
                points.extend(y for y in (x, x+4) if lo <= y <= hi)
            for y in points:
                w = (a*y+b)*y+c
                peak = max(peak, abs(w))
                aligned = min(aligned, sign*w)
            states += 1+(hi-lo)//4
            count += 1
    assert count == (N+1)**2//2
    assert 2*states == comb(N+3, 3) and peak <= den
    assert (aligned > 0) == signed
    return dict(verified_intervals=count, states=2*states,
                maximum=Q(peak, den), least_signed=Q(aligned, den))


def norm(n, p):
    """Squared norm of an integer polynomial, including its constant."""
    d = 2*max(sum(t) for t in p)
    return Q(sum(x*y*moment(n, i+a, j+b, k+c)*2**(d-i-j-k-a-b-c)
                 for (i, j, k), x in p.items() for (a, b, c), y in p.items()), 2**d)


def shift(p, du, dv, dt):
    out = {}
    for (i, j, k), w in p.items():
        for a in range(i+1 if du else 1):
            for b in range(j+1 if dv else 1):
                for c in range(k+1):
                    key = i-a, j-b, k-c
                    z = comb(i, a)*comb(j, b)*comb(k, c)*du**a*dv**b*dt**c
                    out[key] = out.get(key, 0)+w*z
    return out


def stats(p, den, first=False):
    # Conditional Fourier decomposition in one block (X, G).
    f = [shift(p, *v) for v in [(1,0,1), (-1,0,1), (0,1,-1), (0,-1,-1)]]
    keys = set().union(*f)
    def energy(signs):
        poly = {k: sum(s*g.get(k, 0) for s, g in zip(signs, f)) for k in keys}
        return norm(N-1, poly)/(4*den)**2
    energies = [energy(s) for s in [(1,1,1,1), (1,-1,1,-1),
                                    (1,1,-1,-1), (1,-1,-1,1)]]
    var = norm(N, p)/den**2
    assert sum(energies) == var
    peak = sum(energies[1:])/2
    if first:
        peak += energies[2]/2
    d = max(8*i+9*j+4*k for i, j, k in p) if first else max(map(degree, p))
    return dict(degree=d, variance=var, low_band=N*A**2, band_share=N*A**2/var,
                peak=peak, ratio=d*d*peak/var**2, flag_only=energies[2])


def certificate(src, order, cheap, cap):
    first, signed = src == 'first', src == 'signed'
    p, den = repair(raw(HERE/(src+'.txt')))
    assert max(i+j+k for i, j, k in p) == order and p[cheap, order-cheap, 0]
    data = stats(p, den, first)
    assert data['degree'] == cap
    return dict(**check_box(p, den, signed),
                at_235_low=Q(value(p, 235, 0, N), den),
                at_235_high=Q(value(p, 0, 235, -N), den), **data)


def run():
    assert sum(comb(N, (N-x)//2)*x*reference(x) for x in range(1, N+1, 2)) == (
        N*A*2**(N-1)*(2*N)**21)
    return dict(aligned=N*A, first=certificate('first', 11, 4, 95),
                majority=certificate('coefficients', 11, 4, 91),
                signed=certificate('signed', 13, 5, 107))


def display(x):
    return format(round(x, 12), '.12f')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), default=display, indent=2))

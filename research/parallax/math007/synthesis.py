"""Finite, deterministic search over hard sets and fractional spectral filters."""
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import lcm

TOKENS = 12


def transform(values):
    """Unnormalised Walsh transform, also used for synthesis."""
    a = list(values)
    if not a or len(a) & (len(a)-1):
        raise ValueError("expected a power-of-two table")
    step = 1
    while step < len(a):
        for j in range(0, len(a), step*2):
            for i in range(j, j+step):
                a[i], a[i+step] = a[i]+a[i+step], a[i]-a[i+step]
        step *= 2
    return tuple(a)


def allocations(n, total=TOKENS):
    if n == 1:
        yield (total,)
        return
    for k in range(total+1):
        for tail in allocations(n-1, total-k):
            yield (k,)+tail


@cache
def loads(p):
    a = [0]
    for x in p:
        a += [y+x for y in a]
    return tuple(a)


def adjacent(p):
    for i, x in enumerate(p):
        if x:
            for j in range(len(p)):
                if i != j:
                    q = list(p)
                    q[i] -= 1
                    q[j] += 1
                    yield tuple(q)


class Spectrum:
    def __init__(self, table):
        self.a = transform(table)
        self.n = len(table).bit_length()-1
        self.den = len(table)**2
        self.w = [(s, x*x) for s, x in enumerate(self.a) if s and x]
        self.V = F(sum(w for _, w in self.w), self.den)
        self.d = max((s.bit_count() for s, _ in self.w), default=0)

    def hit(self, mask):
        return F(sum(w for s, w in self.w if s & mask), self.den)

    def cover(self, k):
        if not 1 <= k <= self.n:
            raise ValueError("invalid set size")
        chosen = 0
        for _ in range(k):
            bits = (1 << i for i in range(self.n) if not chosen >> i & 1)
            chosen |= max(bits, key=lambda b: self.hit(chosen | b))
        sets = (sum(bits) for bits in combinations([1 << i for i in range(self.n)], k))
        return chosen, max(sets, key=self.hit)


class Filter:
    """Each integer gain uses one common denominator over all allocations."""
    def __init__(self, spec, budget):
        self.spec, self.L = spec, F(budget)
        if self.L <= 0 or spec.n == 0 or TOKENS % spec.n:
            raise ValueError("positive budget and a dimension dividing 12 required")
        a, b = self.L.numerator, TOKENS*self.L.denominator
        den = lcm(*(b+a*i for i in range(TOKENS+1)))
        self.gain = tuple(a*i*den//(b+a*i) for i in range(TOKENS+1))
        self.den = den*spec.den

    def units(self, p):
        t = loads(p)
        return sum(w*self.gain[t[s]] for s, w in self.spec.w)

    def score(self, p):
        return F(self.units(p), self.den)

    def best(self, space):
        return min(space, key=lambda p: (-self.units(p), p))

    def search(self):
        n = self.spec.n
        path = [(TOKENS//n,)*n]
        while True:
            nxt = self.best(adjacent(path[-1]))
            if self.units(nxt) <= self.units(path[-1]):
                return path
            path.append(nxt)

    def residual(self, p):
        t = loads(p)
        b = tuple(F(a, len(self.spec.a))/(1+self.L*t[s]/TOKENS)
                  for s, a in enumerate(self.spec.a))
        return transform(b)

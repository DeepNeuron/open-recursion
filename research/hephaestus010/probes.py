"""Exact designs for the two response mechanisms of HEPHAESTUS-009."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb
import json

X = tuple(range(8))
KNOWN = (0, 1, 2, 3)
PAIRS = tuple(permutations(X, 2))
# Names in order: equal first, identity, one external, swap, chain,
# equal external, two external. Relabel inputs as 0,1 and new outputs
# in order as 2,3. Keep the smaller code across both orientations.
CODES = ('00', '01', '02', '10', '12', '22', '23')


def _check(row):
    if any(type(x) is not int or x not in X for x in row):
        raise ValueError("expected symbols 0 through 7")


def partial(side, y):
    return tuple(y if i in side else i for i in X)


@lru_cache(None)
def worlds(blind):
    sides = tuple(combinations(X, 4)) if blind else (KNOWN, X[4:])
    return ((X,) + tuple((y,)*8 for y in X),
            tuple(partial(side, y) for side in sides for y in X))


def classify(inputs, outputs, *, blind=True):
    """Only for a guaranteed shared map. Reject impossible observations."""
    inputs, outputs = tuple(inputs), tuple(outputs)
    _check(inputs + outputs)
    if len(inputs) != len(outputs):
        raise ValueError("missing response")
    feasible = [label for label, maps in zip(('global', 'partial'), worlds(blind))
                if any(tuple(f[i] for i in inputs) == outputs for f in maps)]
    if not feasible:
        raise ValueError("outside both map families")
    return feasible[0] if len(feasible) == 1 else None


def design(blind):
    """Synthesize a separating set and count identity-path obstructions."""
    g, h = worlds(blind)
    counts = []
    for size in range(9):
        solutions, blocked = [], 0
        for xs in combinations(X, size):
            def responses(maps):
                return {tuple(f[i] for i in xs) for f in maps}
            common = responses(g) & responses(h)
            if not common:
                solutions.append(xs)
            blocked += xs in common
        counts.append(blocked)
        if solutions:
            return dict(inputs=solutions[0], optimal_sets=len(solutions),
                        identity_obstructions=counts)
    raise AssertionError("no separating set")


def pattern(x, z, a, b):
    """Queries x,z and corresponding outputs a,b."""
    _check((x, z, a, b))
    if x == z:
        raise ValueError("distinct probes required")

    def code(i, j, u, v):
        names = list(dict.fromkeys((i, j, u, v)))
        return str(names.index(u)) + str(names.index(v))
    return min(code(x, z, a, b), code(z, x, b, a))


def counts(maps):
    hist = dict.fromkeys(CODES, 0)
    for f, g in maps:
        for x, z in PAIRS:
            hist[pattern(x, z, f[x], g[z])] += 1
    return tuple(hist.values())


def shared(y, side=None):
    fs = (X, (y,)*8) if side is None else (
        partial(side, y), partial(set(X)-set(side), y))
    return counts((f, f) for f in fs)


def separate(y, w):
    return counts(product((X, (y,)*8), (X, (w,)*8)))


def dot(row, weights):
    return sum(x*y for x, y in zip(row, weights))


@lru_cache(None)
def synthesize():
    """Try corners on six coordinates, solve neutrality for the chain.

    This restricted search supplies a witness. A dual bound in the
    research note and Score.lean establishes optimality over the box.
    """
    g, h = shared(0), shared(0, KNOWN)
    same, diff = separate(0, 0), separate(0, 1)
    candidates = []
    chain = CODES.index('12')
    for signs in product((-1, 1), repeat=6):
        w = list(signs)
        w.insert(chain, 0)
        w[chain] = F(-dot(diff, w), diff[chain])
        if abs(w[chain]) <= 1 and dot(same, w) == 0:
            candidates.append((min(dot(g, w), -dot(h, w)), tuple(w)))
    return max(candidates)[1]


def vote(x, z, a, b, die):
    """Use a fresh independent uniform die in 1..6 for exact rounding."""
    if type(die) is not int or not 1 <= die <= 6:
        raise ValueError("expected a die in 1..6")
    weight = synthesize()[CODES.index(pattern(x, z, a, b))]
    return int(die <= 3*(1+weight))


def decision(n, k):
    """Anytime rule after n pairs with k positive votes. Stop on first call."""
    if type(n) is not int or type(k) is not int or not 0 <= k <= n:
        raise ValueError("impossible vote count")
    j = min(k, n-k)
    numerator = 2**(n+1) - sum(comb(n+1, i) for i in range(j+1))
    if numerator < 40*(n+1)*comb(n, j):
        return None
    return "global" if k > n-k else "partial"


@lru_cache(None)
def cut(n):
    """Maximum k on the partial side of the symmetric stopping boundary."""
    mass, cell = 2**(n+1), 1
    for k in range(n//2+1):
        mass -= cell
        if mass < 40*(n+1-k)*cell:
            return k-1
        cell = cell*(n+1-k)//(k+1)
    raise AssertionError("center must abstain")


def operating(p, horizon):
    """Exact first-passage probabilities for iid positive votes."""
    if not isinstance(p, F) or not 0 <= p <= 1 or type(horizon) is not int or horizon < 0:
        raise ValueError("expected a probability and nonnegative horizon")
    up, den = p.numerator, p.denominator
    down = den-up
    live = [1]
    pos = neg = 0
    for n in range(1, horizon+1):
        stop = cut(n)
        pos, neg = pos*den, neg*den
        live = [live[0]*down] + [live[i-1]*up + live[i]*down for i in range(1, n)] + [live[-1]*up]
        if stop >= 0:
            neg += sum(live[:stop+1])
            pos += sum(live[n-stop:])
            live[:stop+1] = live[n-stop:] = [0]*(stop+1)
    assert pos+neg+sum(live) == den**horizon
    return tuple(F(m, den**horizon) for m in (pos, neg, sum(live)))


def report(horizon=1024):
    weights = synthesize()
    g, h = shared(0), shared(0, KNOWN)
    rates = {}
    for label, row, rho in [('independent', g, 0), ('global_half', g, F(1, 2)),
                            ('global_full', g, 1), ('partial_half', h, F(1, 2)),
                            ('partial_full', h, 1)]:
        p = (1 + rho*F(dot(row, weights), sum(row)))/2
        rates[label] = dict(positive_vote=str(p), **dict(zip(
            ('global', 'partial', 'abstain'), map(float, operating(p, horizon)))))
    n, k, a, b = fixed_design()
    fixed = dict(pairs=n, global_threshold=k, miss_global=float(a), miss_partial=float(b))
    return dict(exploratory_half_floor=fixed, known=design(False), blind=design(True), codes=CODES,
                weights=list(map(str, weights)), counts=[g, h, separate(0, 0), separate(0, 1)],
                pairs=horizon, decisions=rates)


def fixed_design():
    """Exploratory. Require sharing >= 1/2, fixed iid pairs, no abstention.

    Minimize pairs for a deterministic threshold on the positive vote count.
    """
    for n in range(1, 1025):
        # At the least favorable rate, p_G=11/16 and p_H=53/112.
        miss, false = 0, 112**n
        for k in range(n+1):
            if 20*miss <= 16**n and 20*false <= 112**n:
                return n, k, F(miss, 16**n), F(false, 112**n)
            miss += comb(n, k)*11**k*5**(n-k)
            false -= comb(n, k)*53**k*59**(n-k)
    raise AssertionError("no threshold within search cap")


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))

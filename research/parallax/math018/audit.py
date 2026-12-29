"""PRE-3118. All decisions use integers or fractions. No tail sampling."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import permutations
import json
from math import comb, factorial, lcm


def levels(n, j, max_k):
    """Coefficients of (1-z)^j (1+z)^(n-j) by logarithmic differentiation."""
    out = [1, n - 2*j]
    for k in range(1, max_k):
        num = (n-2*j)*out[k] - (n-k+1)*out[k-1]
        q, r = divmod(num, k+1)
        assert r == 0
        out.append(q)
    return out[:max_k+1]


def moments(n, d, b):
    """One derivative on n nonpivot bits. Scale by b^d, where a=1/b.

    Return the size of the central set and its vertex and integrated
    energies summed over points, followed by both full energies.
    """
    max_k = min(n, 2*d-2)
    center = [0]*(max_k+1)
    for j in range(n+1):
        if 25*(n-2*j)**2 < 36*d*n:
            count = comb(n, j)
            for m, z in enumerate(levels(n, j, max_k)):
                center[m] += count*z
    den = lcm(*range(1, d+1))
    vertex = integral = 0
    full_v = full_i = 0
    for k in range(1, d, 2):
        norm = comb(n, k)*b**(2*(d-k-1))*2**n
        full_v += norm
        full_i += norm*(den//(k+1))
        for l in range(1, k+1, 2):
            # Product by symmetric difference. c is intersection size.
            pair = 0
            for c in range(max(0, k+l-n), l+1):
                m = k+l-2*c
                pair += center[m]*comb(m, k-c)*comb(n-m, c)
            term = (1 if k == l else 2)*pair*b**(2*d-2-k-l)
            vertex += term
            integral += term*(den//(1+(k+l)//2))
    assert 0 <= integral <= full_i and 0 <= vertex <= full_v
    assert full_i*(n+1) == den*2**n*sum(
        comb(n+1, k)*b**(2*d-2*k) for k in range(2, d+1, 2))
    return center[0], vertex, Q(integral, den), full_v, Q(full_i, den)


def direct(n, d, b):
    """Independent expansion with explicit point, mask and ordered path loops."""
    masks = [m for m in range(1, 1 << n) if m.bit_count() < d and m.bit_count() % 2]
    cv = ci = tv = ti = central = 0
    for x in range(1 << n):
        row = defaultdict(int)
        for m in masks:
            k = m.bit_count()
            row[k] += (-1)**((x & m).bit_count()) * b**(d-1-k)
        v = sum(row.values())**2
        i = sum(Q(a*z, 1+(k+l)//2) for k, a in row.items() for l, z in row.items())
        tv += v
        ti += i
        if 25*(n-2*x.bit_count())**2 < 36*d*n:
            central += 1
            cv += v
            ci += i
    assert (central, cv, ci, tv, ti) == moments(n, d, b)
    for subset in range(1 << n):
        inside = [m for m in masks if m & subset == m]
        for k in range(1, d, 2):
            retained = sum(m.bit_count() == k for m in inside)
            assert retained == comb(subset.bit_count(), k)
            assert retained*n <= subset.bit_count()*comb(n, k)
    paths = defaultdict(lambda: defaultdict(int))
    for mask in range(1, 1 << (n+1)):
        k = mask.bit_count()
        if k % 2 or k > d:
            continue
        mass = b**(2*d-2*k)*(factorial(d)//factorial(k))
        for path in permutations(i for i in range(n+1) if mask >> i & 1):
            for j, item in enumerate(path):
                paths[path[:j]][item] += mass
    for prefix, weights in paths.items():
        assert set(weights) == set(range(n+1))-set(prefix)
        assert len(set(weights.values())) == 1
    return 1 << n, len(paths)


def ceiling(x, digits):
    scale = 10**digits
    return -((-scale*x.numerator)//x.denominator)


def sample(d):
    n = 12*d
    center, v, i, tv, ti = moments(n, d, 4)
    rare = Q(2**n-center, 2**n)
    return dict(degree=d, nonpivot=n, support_below_minimum=rare < Q(1, 2**(d-1)),
                vertex_upper_in_trillionths=ceiling(Q(v, tv), 12),
                integrated_upper_in_trillionths=ceiling(i/ti, 12),
                vertex_pass=10000*v <= tv, integrated_pass=10000*i <= ti)


def audit():
    counts = [direct(n-1, d, 2) for n in [5, 7, 9] for d in (2, 4)]
    tau = Q(39, 40)**512
    assert 20*tau < Q(1, 10000)
    return dict(subsets=sum(x for x, _ in counts), prefixes=sum(y for _, y in counts),
                samples=[sample(d) for d in (64, 128, 256)],
                certificate_upper_in_trillionths=ceiling(20*tau, 12), discrepancies=0)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(audit(), indent=2, sort_keys=True))

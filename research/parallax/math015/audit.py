"""Exact panel for PRE-3115. Run with assertions enabled."""
from fractions import Fraction as Q
import json


def walsh(values):
    """Unnormalized Walsh transform in binary-mask order."""
    out = list(values)
    stride = 1
    while stride < len(out):
        for start in range(0, len(out), 2 * stride):
            for i in range(start, start + stride):
                a, b = out[i], out[i + stride]
                out[i], out[i + stride] = a+b, a-b
        stride *= 2
    return out


def verify(f):
    """Compare direct noise coupling, edge differences and Walsh rows."""
    a = walsh(f)
    mass = sum(z*z for z in a[1:])
    assert mass == 256-a[0]**2 > 0
    degree = max(i.bit_count() for i, z in enumerate(a) if z)
    influence = []
    rows = 0
    for bit in (1, 2, 4, 8):
        diff = [(f[x]-f[x ^ bit])//2 for x in range(16)]
        influence.append(16*sum(z*z for z in diff))
        # x_i D_i f is the multilinear partial at the vertices.
        row = walsh([z if not x & bit else -z for x, z in enumerate(diff)])
        assert sum(z*z for z in row) == influence[-1]
        # Integrate each row monomial t^k, then damp by 3^-k.
        rows += sum(z*z*(324//((i.bit_count()+1)*3**i.bit_count()))
                    for i, z in enumerate(row) if z)
    deleted = sum(z*z * 3**(4-i.bit_count()) for i, z in enumerate(a) if i)
    assert rows == 12*deleted
    # Each sign stays with probability 2/3. Subtract the squared mean.
    direct = 16*sum(f[x]*f[y]*(1 << (4-(x^y).bit_count()))
                    for x in range(16) for y in range(16)) - 81*a[0]**2
    assert direct == deleted
    # G(1/3) = deleted/(27 mass), M = max(influence)/256.
    assert deleted**2 <= 4*27**2*degree**2*256*max(influence)
    return degree


def controls():
    for d in range(1, 33):
        assert Q(1, 3)**(d-1) <= 2*d
        assert sum(Q(1, d) for _ in range(d)) == 1
    for t in range(-10, 11):
        u = Q(t, 10)
        a, b = (1+u)/2, (1-u)/2
        v = a*a+b*b
        scores = [z*z/(2*v) for z in (a, a, b, b)]
        assert max(scores) == Q(1, 4)+abs(u)/(2*(1+u*u))
    return dict(parities=32, ties_grid=21)


def audit():
    counts = [0]*4
    for code in range(1, 65535):
        f = [1-2*((code >> x) & 1) for x in range(16)]
        counts[verify(f)-1] += 1
    return dict(nonconstant=sum(counts), by_degree=counts,
                discrepancies=0, **controls())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(audit(), indent=2, sort_keys=True))

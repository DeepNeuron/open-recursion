"""Exact checks of the analytic examples, outside the registered panel."""
from fractions import Fraction as F
if __package__:
    from .oracle import walsh
else:
    from oracle import walsh


def local_matrix(a):
    """Matrix of multiplication by 1-f² in the Walsh basis."""
    c = [sum(b*a[s ^ t] for s, b in enumerate(a)) for t in range(len(a))]
    return [[int(s == t) - c[s ^ t] for t in range(len(a))] for s in range(len(a))]


def psd(matrix):
    """Rational Schur complements. Zero diagonal forces a zero row."""
    m = matrix
    while m:
        x, v = F(m[0][0]), m[0][1:]
        if x < 0 or (not x and any(v)):
            return False
        m = [[y - (a*b/x if x else 0) for y, b in zip(row[1:], v)]
             for row, a in zip(m[1:], v)]
    return True


def flat_example():
    # n=8, a=1/4. Every 5x5 principal submatrix is diagonally dominant.
    # A six-index principal block on six singletons has negative row sum.
    a = [F(int(s.bit_count() == 1), 4) for s in range(256)]
    m = local_matrix(a)
    off = max(abs(x) for x in m[0][1:])
    block = [[m[1 << j][1 << k] for k in range(6)] for j in range(6)]
    return m[0][0], off, sum(block[0]), max(walsh(a)), psd(block)


def verify_rank(a):
    """Check grouped XOR correlations, powers and coordinate allocation exactly."""
    n = (len(a)-1).bit_length()
    m = local_matrix(a)
    f = walsh(a)
    if psd(m) != (max(map(abs, f)) <= 1):
        raise ArithmeticError('localizing matrix')
    if walsh(m[0]) != [1-x*x for x in f]:
        raise ArithmeticError('slack transform')
    total = 0
    for i in range(n):
        d = [c if s >> i & 1 else F(0) for s, c in enumerate(a)]
        b = [c/(s.bit_count() or 1) for s, c in enumerate(d)]
        h = walsh(b)
        c = [sum(v*b[s ^ t] for s, v in enumerate(b)) for t in range(len(b))]
        if len(h)*sum(z*z for z in c) != sum(x**4 for x in h):
            raise ArithmeticError('fourth moment')
        total += sum(x*y for x, y in zip(walsh(d), h))/len(h)
    if total != sum(x*x for x in a[1:]):
        raise ArithmeticError('allocation')
    return total

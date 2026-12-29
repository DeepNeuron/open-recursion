"""Exact scalar bounds for §4 with seed x_1. No enumeration of the large cube."""
from fractions import Fraction as F


def bounds(s):
    if s < 5 or s % 2:
        raise ValueError('use even s >= 6')
    root = 2**s
    m, k, L = root**2, 8*s+3, 7*s+2
    # Relative error for derivative norms is at most k^5/sqrt(m).
    u = F(k**5, root)
    if u >= 1:
        raise ValueError('increase s until the Taylor error is small')
    e = F(1, k)
    low, high = 1-u, 1+u+e**2
    # sqrt(M(Y)) / (k/m) and sqrt(Var(Y)) / (k/sqrt(m))
    # both belong to [low,high].
    return dict(ratio_lower=(1+e)**2*low**2/high**4,
                ratio_upper=(1+e)**2*high**2/low**4,
                projection_upper=(F(1, 2**(s//2)) + e**2/(root*low))**2,
                kurtosis_lower=F(root, 8*k**8*L**4)/high**4)


def verify():
    result = bounds(256)
    if not (result['ratio_lower'] > 1 and result['ratio_upper'] < F(1001, 1000)
            and result['projection_upper'] < F(1, 2**255)
            and result['kurtosis_lower'] > 2**120):
        raise ArithmeticError(result)
    return result


if __name__ == '__main__':
    for name, value in verify().items():
        print(name, float(value))

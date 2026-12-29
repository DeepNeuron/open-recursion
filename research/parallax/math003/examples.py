"""Exact examples independent of the registered panel."""
from fractions import Fraction as F
from math import comb


def rare_blocks(k, m):
    """Average m independent indicators of k all-positive bits."""
    p = F(1, 2**k)
    v = p*(1-p)/m
    M = p/(2*m*m)
    keep = sum(F(comb(k, j)**2, comb(m*k, j)) for j in range(1, k+1))*p**2/v
    block_kurtosis = ((1-p)**3+p**3)/(p*(1-p))
    C = 2*(1-p)/block_kurtosis
    return dict(variance=v, influence=M, kept_fraction=keep,
                slice_kurtosis_lower=4*(1-p)**4/(p*k**4),
                block_kurtosis=block_kurtosis,
                certified_fraction=v*v/(16*C*M))


def selector(s):
    """Fourier and spatial energies of the spike alone. No large arrays."""
    m, N = 2**(2*s), 2**(3*s)
    p = F(1, m*m)
    return dict(data=p/N, tag=p, gate=p/2, address=p/2, degree=7*s+2)


if __name__ == '__main__':
    for k, m in [(8, 16), (16, 256), (32, 1024), (64, 4096)]:
        print(k, m, {a: float(v) for a, v in rare_blocks(k, m).items()})

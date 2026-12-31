"""Exploratory extension. Past average only, no downstream certificate."""
from .renewal import GRID, _nat, _floor_edge


def average_lower(d, n, k):
    """99% anytime lower bound in GRID ticks for predictable refresh rates.

    Use only for a protocol fixing multiplier 3/2 in advance. A separate
    guarantee from the fixed-horizon constant-rate procedure.
    """
    if _nat(d) < 2 or not _nat(n) or _nat(k) > n:
        raise ValueError("invalid challenge counts")
    unit = 2*d*GRID
    target = 3**k * unit**n

    def reaches(t):
        return 100 * 2**k * (unit + (d-1)*t)**n >= target

    if reaches(0):
        return 0
    if not reaches(GRID):
        return None
    return _floor_edge(0, GRID, reaches)


if __name__ == "__main__":
    print(average_lower(8, 256, 112))

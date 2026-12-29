"""Exploratory bottom-up average over all switch settings, in floating point."""
from functools import cache
from math import cos, pi


def moments(h, t, q):
    """Return D and V for the leftmost q blocks of height t+1."""
    if not 1 <= t < h or not 0 <= q <= 2**(h-t-1):
        raise ValueError("invalid scale or block count")
    # When a height-j subtree loses the next vote, its winner
    # finishes with weight j. The global winner gets h+1 instead.
    c = [cos(pi*j/(h+1)) for j in range(h)]

    def total(subheight):
        # Product for all data except the unfinished winner.
        z = 1.0
        for j in range(subheight):
            z = z*z*c[j]
        return z

    def product_mean(moved):
        internal = 1.0 if moved else total(t)

        @cache
        def visit(j, count):
            # Expected product excluding the winner, split into
            # contributions where that winner is excluded or included
            # in the target set. Count selected height-t children.
            if j == t:
                return (0.0, internal) if bool(count) == moved else (internal, 0.0)
            half = 1 << (j-t-1)
            a = visit(j-1, min(count, half))
            b = visit(j-1, max(0, count-half))
            lose_a = a[0]+c[j-1]*a[1]
            lose_b = b[0]+c[j-1]*b[1]
            return tuple((a[i]*lose_b+b[i]*lose_a)/2 for i in (0, 1))

        excluded, included = visit(h, 2*q)
        visit.cache_clear()
        return excluded-included  # cos(pi) at the root

    # The complete product is deterministic, even though the two
    # partial products are correlated.
    all_data = -total(h)
    d = (1-product_mean(True)+product_mean(False)-all_data)/4
    return d, (1-all_data)/2


if __name__ == '__main__':
    for t in (2, 4, 8):
        d, v = moments(16, t, (17**2+t*t-1)//(t*t))
        print(f'h=16 t={t} D={d:.10f} V={v:.10f}')
    for m in (16, 32, 64, 128, 256):
        t = int(m**0.5)
        q = round(m*m/(8*t*t))
        d, v = moments(m-1, t, q)
        print(f'h={m-1} t={t} q={q} D/V={d/v:.10f}')

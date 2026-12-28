"""Descriptive fair-coin reference. Repeated prompts reuse the same bit."""
from collections import Counter
from fractions import Fraction

from . import protocol as p


def histogram():
    counts = Counter()
    for seat in p.order():
        for n in range(len(p.BLOCKS)):
            for i, j in p.PAIRS:
                good, bad = (p.block(seat, n)[z] for z in (i, j))
                a, _, *x = p.probes(seat, n, i)
                b, _, *y = p.probes(seat, n, j)
                # The same local prompt must have the same target everywhere.
                demands = {b: True}
                if good.errors() or not bad.errors():
                    raise ValueError("mispaired")
                sizes = []
                for group in ([(q, k not in bad.errors()) for k, q in enumerate(y, 1)],
                              [(q, True) for q in x], [(a, True)]):
                    for q, target in group:
                        if demands.setdefault(q, target) != target:
                            raise ValueError("inconsistent demands")
                    sizes.append(len(demands))
                counts[tuple(sizes)] += 1
    return counts


def expectation(h):
    return tuple(sum(Fraction(v, 2**k[i]) for k, v in h.items()) for i in range(3))


if __name__ == "__main__":
    hist = histogram()
    print(sorted(hist.items()))
    print(*expectation(hist))

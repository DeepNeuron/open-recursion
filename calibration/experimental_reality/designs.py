"""Three-channel experiments with one nuisance mode and one exception per world."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product

# Each setting specifies nominal couplings to the physical source, in order.
BEST = ((0, 0, 1), (0, 1, 0), (1, 0, 1), (1, 1, 0), (1, -1, -1))
SWITCHES = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1))


def cross(u, v):
    a, b, c = u
    d, e, f = v
    return b * f - c * e, c * d - a * f, a * e - b * d


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def triple_margin(triple):
    """Minimum of max |p dot w| over w with unit 1-norm for three rows."""
    a, b, c = triple
    columns = (cross(b, c), cross(c, a), cross(a, b))
    det = abs(dot(a, columns[0]))
    if not det:
        return Fraction()
    maximum = max(
        sum(abs(dot(row, q)) for row in zip(*columns, strict=True))
        for q in product((-1, 1), repeat=3)
    )
    return Fraction(det, maximum)


def enumerate_designs():
    # Negating a setting is absorbed into its unknown signed amplitude.
    vectors = [
        v for v in product((0, 1, -1), repeat=3) if next((x for x in v if x), 0) > 0
    ]
    values = {triple: triple_margin(triple) for triple in combinations(vectors, 3)}
    return Counter(
        min(values[t] for t in combinations(schedule, 3))
        for schedule in combinations(vectors, 5)
    )


def boundary_record(radius=1):
    """Construct both histories at equality. Trial indices are zero based."""
    if type(radius) is not int or radius <= 0:
        raise ValueError("positive integer radius required")
    a, b = (1, 0, 2), (0, 1, 4)
    real, fake = [], []
    for p, u, v, h in zip(
        BEST, (2, 0, 12, 0, 16), (2, 0, -2, 0, -12), (-1, 0, 1, 0, -1), strict=True
    ):
        e = (h, h, -h)
        real.append(
            tuple(
                radius * (14 * t - u * x - z) for t, x, z in zip(p, a, e, strict=True)
            )
        )
        fake.append(tuple(radius * (v * y + z) for y, z in zip(b, e, strict=True)))
    # The physical account discards trial 1. The artifact discards trial 3.
    record = real.copy()
    record[1] = fake[1]
    return tuple(real), tuple(fake), tuple(record)


if __name__ == "__main__":
    for margin, count in sorted(enumerate_designs().items()):
        print(f"margin={margin} designs={count}")
    print("indistinguishable at amplitude 14 and radius 1", boundary_record()[2])

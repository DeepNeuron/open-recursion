"""Public worked examples only. Tuples hold the faulty and required predictions."""

from fractions import Fraction


def pooled(groups):
    naive = sum(Fraction(n, d) for n, d in groups) / len(groups)
    return naive, Fraction(sum(n for n, _ in groups), sum(d for _, d in groups))


def window(events):
    return sum(10 <= x <= 20 for x in events), sum(10 <= x < 20 for x in events)


def newest(rows):
    # Each row is (timestamp, revision, value). Arrival order breaks a faulty tie.
    return max(rows, key=lambda r: r[0])[2], max(rows, key=lambda r: r[:2])[2]


def distinct(rows):
    # Each row is (site, local reading number).
    return len({number for _, number in rows}), len(set(rows))


def worked():
    return (
        (pooled(((1, 2), (3, 6))), pooled(((1, 2), (6, 6)))),
        (window((9, 10, 19)), window((9, 10, 19, 20))),
        (newest(((5, 2, 9), (5, 1, 3))), newest(((5, 1, 3), (5, 2, 9)))),
        (distinct((("x", 1), ("x", 1))), distinct((("x", 1), ("y", 1)))),
    )

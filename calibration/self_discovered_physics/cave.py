"""Fixtures and splits. The search sees only ordered, anonymous numeric rows."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt

from .discover import infer, replay, reuse
from .words import play, survivors

# The letter order carries no position information.
PORTS = dict(zip("KTWMAXDBJ", (0, 5, 1, 8, 3, 12, 6, 2, 4), strict=True))


def walk(start, goal):
    """A click for each successful move. A stop is observable."""
    here = PORTS[start]
    while here != PORTS[goal]:
        here += 1 if here < PORTS[goal] else -1
        yield "•"


def count(start, goal):
    return sum(1 for _ in walk(start, goal))


def distance(measure=count):
    pairs = ("KW", "WA", "KJ", "BT", "TM", "TK", "AW", "AA", "MT", "WD")

    def row(a, b):
        return measure("K", a), measure("K", b), measure(a, b)

    return (
        [row(*p) for p in pairs],
        [row(a, b) for a, b in product(PORTS, repeat=2) if a + b not in pairs],
    )


def tape(a, b):
    return "".join(walk(a, b))


def arrival(a, b, dial):
    elapsed = Q(0)
    for _ in walk(a, b):
        elapsed += Q(1, dial)
    return elapsed


def propagation(chart):
    def row(a, b, v):
        d = chart.predict((count("K", a), count("K", b)))
        if d is None:
            raise ValueError("chart abstained")
        return d, v, arrival(a, b, v)

    probes = [("K", p, 1) for p in "KWA"] + [
        ("T", "K", 2),
        ("D", "W", 3),
        ("X", "J", 4),
        ("B", "A", 2),
        ("M", "B", 5),
        ("M", "M", 4),
        ("J", "K", 6),
    ]
    # Across the split even (derived separation, dial) must be new.
    seen = {}
    for a, b in combinations(PORTS, 2):
        for v in range(1, 9):
            r = row(a, b, v)
            seen[r[:-1]] = r
    rows = [row(*p) for p in probes]
    return rows, [v for k, v in seen.items() if k not in {r[:-1] for r in rows}]


def reflection():
    # Trace the straight line from (0,h) to the image (b,-k).
    def row(b, h, k):
        slope = Q(-k - h, b)
        return b, h, k, -h / slope

    probes = [
        (1, 1, 1),
        (4, 2, 2),
        (2, 3, 3),
        (3, 1, 2),
        (2, 1, 3),
        (5, 3, 1),
        (1, 2, 4),
        (2, 1, 1),
        (5, 1, 4),
        (3, 4, 2),
        (1, 3, 2),
        (6, 4, 1),
        (3, 2, 1),
        (6, 1, 3),
        (4, 3, 4),
        (7, 4, 3),
        (8, 2, 5),
        (5, 5, 2),
    ]
    return (
        [row(*p) for p in probes],
        [row(*p) for p in product(range(1, 9), repeat=3) if p not in probes],
    )


def transmit(x, ratio, depth):
    """Unit screen distance. Compute squared direction components, then intercept."""
    sine2 = x * x / (depth * depth + x * x) / (ratio * ratio)
    if sine2 >= 1:
        return None
    square = sine2 / (1 - sine2)
    y = Q(isqrt(square.numerator), isqrt(square.denominator))
    if y * y != square:
        raise ValueError("fixture needs a rational intercept")
    return y


def refraction(ratio=Q(5, 3), depth=3):
    # Pick offsets admitting exact rational intercepts via a conic secant.
    # q and the optical parameters never enter a row.
    def row(q):
        x = 2 * ratio * depth * q / (ratio * ratio - 1 - q * q)
        return x, transmit(x, ratio, depth)

    return (
        [row(Q(i, 12)) for i in range(12)],
        [row(Q(i, 48)) for i in range(1, 60) if i % 4 or i >= 48],
    )


def show_tapes():
    recordings, checks = distance(tape)
    pools = list(survivors(recordings))
    (table,) = pools[-1]
    print("Tape survivors", [len(p) for p in pools])
    print("Tape hits", sum(play(table, a, b) == t for a, b, t in checks))


def trials():
    samples = distance()
    chart = replay(samples[0])[-1].after
    return (
        ("Distance", "abd", samples),
        ("Propagation", "dvt", propagation(chart)),
        ("Reflection", "bhkp", reflection()),
        ("Refraction", "xy", refraction()),
    )


def transfer_grid():
    return [
        (count("K", a), count("K", b), v, arrival(a, b, v))
        for a, b, v in product("KWBAJ", "KWBAJ", range(1, 6))
    ]


def run():
    show_tapes()
    for (name, names, (rows, held)), prefix in zip(trials(), (5, 3, 3, 2), strict=True):
        trace = replay(rows)
        law = trace[-1].after
        old = trace[prefix - 1].after
        print(name, law.formula(names), "nullity", trace[-1].nullity)
        print(
            "frozen",
            old.formula(names),
            sum(old.predict(r[:-1]) == r[-1] for r in held),
            "/",
            len(held),
        )
        for i, (r, t) in enumerate(zip(rows, trace, strict=True), 1):
            if t.before != r[-1]:
                print(i, t.before, "→", r[-1], t.after and t.after.formula(names))
        print(
            "held out", sum(law.predict(r[:-1]) == r[-1] for r in held), "/", len(held)
        )

    grid = transfer_grid()
    raw, _ = infer(grid, 4)
    print("Without reuse", raw.formula("abvt"))
    chart, _ = infer(distance()[0], 2)
    for pair, (law, dim) in reuse(grid, chart, 2):
        print("Reuse", pair, law and law.formula("uvt"), "nullity", dim)


if __name__ == "__main__":
    run()

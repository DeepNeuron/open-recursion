"""One desk. State 4x+2y+z gives main, reserve and switch respectively."""
from collections import Counter, defaultdict
from functools import lru_cache

STATES = tuple(range(8))
FAULTS = (4, 2, 1)
SENSORS = tuple(m for m in range(0, 256, 2) if m.bit_count() == 4)
ZERO = (0, 0, 0)


def runs(s):
    return bool(s & 4 or (s & 2 and s & 1))


def signature(s, law=runs):
    return sum(f for f in FAULTS if law(s) and not law(s & ~f))


def bit(mask, s):
    return (mask >> s) & 1


def shape(mask, law=runs):
    return tuple(tuple(sorted(sum(law(s) == up and bit(mask, s) == b for s in STATES)
                              for b in (0, 1))) for up in (False, True))


def partition(sensors, law=runs):
    cells = defaultdict(list)
    for s in STATES:
        cells[(law(s), *(bit(m, s) for m in sensors))].append(s)
    return cells


def rule(weights):
    """Input is mass by signature. Return two predictions and one protected bit."""
    mass = sum(weights.values())
    counts = {f: sum(n for code, n in weights.items() if code & f) for f in FAULTS}
    marginal = sum(f for f in FAULTS if 2*counts[f] > mass)
    joint = min(weights, key=lambda v: (-weights[v], v))
    return marginal, joint, max(FAULTS, key=counts.get)


def loss(truth, decision):
    marginal, joint, protect = decision
    # A clairvoyant observer can prevent exactly one shutdown among the
    # three trials whenever at least one of the failures would matter.
    return ((truth ^ marginal).bit_count(), int(truth != joint),
            int(bool(truth) and not truth & protect))


def total(rows):
    return tuple(map(sum, zip(*rows, strict=True)))


@lru_cache(maxsize=None)
def evaluate(sensors, law=runs):
    rows = []
    for cell in partition(sensors, law).values():
        decision = rule(Counter(signature(s, law) for s in cell))
        rows.extend(loss(signature(s, law), decision) for s in cell)
    return total(rows)


def classify(a, b):
    # a = self loss, b = partner loss
    if a == b:
        return "tie"
    if all(x > y for x, y in zip(a, b, strict=True)):
        return "partner"
    if all(x < y for x, y in zip(a, b, strict=True)):
        return "self"
    return "mixed"


def census(sensors=SENSORS, law=runs, matched=True):
    counts, exact, delta = Counter(), Counter(), [0]*3
    winners = []
    for u in sensors:
        for v in sensors:
            if matched and shape(u, law) != shape(v, law):
                continue
            a, b = evaluate((u,), law), evaluate((v,), law)
            kind = classify(a, b)
            counts[kind] += 1
            for k in range(3):
                delta[k] += a[k]-b[k]
            pooled = evaluate((u, v), law)
            if pooled == ZERO:
                exact[kind] += 1
                if kind == "partner":
                    winners.append((u, v))
    return dict(pairs=sum(counts.values()), counts=dict(counts), signed=delta,
                exact=dict(exact), witness=min(winners, default=None))

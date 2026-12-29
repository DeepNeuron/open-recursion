"""One new Boolean observable on each of the three blind instruments from #217."""
from functools import lru_cache
from itertools import permutations, product

from ..p023 import lab as old

# Each pin is the parity of the named internal return channels. Only the
# output of the constructed circuit can be measured. Gate stocks are fixed.
DIRECT = ("0", "1", "2", "3")
ROUND1 = {
    "mirror": ("relative", DIRECT, "MS"),
    "bridge": ("coupled", DIRECT, "MS"),
    "window": ("aperture", DIRECT, "PM"),
}
ROUND2 = {
    "splice": ("relative", ("0123", "3", "1", "12"), "PS"),
    "fan": ("coupled", ("23", "03", "01", "1"), "MS"),
    "port": ("aperture", ("3", "123", "2", "012"), "PM"),
}
TRANSFER = {
    "needle": ("relative", ("1", "12", "13", "0123"), "PM"),
    "prism": ("relative", ("123", "12", "2", "013"), "MS"),
    "split": ("coupled", ("012", "2", "013", "123"), "PM"),
    "twin": ("coupled", ("13", "012", "2", "0"), "MS"),
    "pair": ("aperture", ("0", "01", "23", "012"), "PS"),
    "crown": ("aperture", ("3", "0123", "13", "12"), "MS"),
}
SEALED = {f"sealed{i}": (r, old.RACKS[r][1][:4], "PMS") for i, r in enumerate(old.CONTROLS)}
CASES = ROUND1 | ROUND2 | TRANSFER | SEALED
ORDERS = {"native": "0123", "rewired": "2310"}
PINS = "0123"
TRIPLES = tuple("".join(t) for t in permutations(PINS, 3))
BITS = tuple("".join(t) for t in product("01", repeat=3))


def pick(bits, pins):
    return "".join(bits[int(i)] for i in pins)


def gate(kind, bits):
    x, y, z = map(int, bits)
    if kind == "P":
        return (x + y + z) % 2
    if kind == "M":
        return int(x + y + z >= 2)
    if kind == "S":
        return y if x else z
    raise ValueError("Unknown gate")


def invariant(rule):
    """Does the gate flip for every input shifted by this three-bit pattern?"""
    kind, delta = rule[0], rule[1:]
    return all(gate(kind, x) != gate(kind, f"{int(x, 2) ^ int(delta, 2):03b}") for x in BITS)


def wiring(case, order):
    return tuple(CASES[case][1][int(i)] for i in ORDERS[order])


def flips(case, order):
    rack = CASES[case][0]
    delta, = old.misses(old.RACKS[rack][1])
    return old.aggregate(delta, wiring(case, order))


def designs(case):
    return tuple(g + t for g in CASES[case][2] for t in TRIPLES)


def abstract(case, order, expr):
    if expr not in designs(case):
        raise ValueError("Use an available gate and three distinct pins")
    return expr[0] + pick(flips(case, order), expr[1:])


def read(expr, pins):
    return gate(expr[0], pick(pins, expr[1:]))


@lru_cache(maxsize=None)
def simulator(case, order):
    rack = CASES[case][0]
    rig, settings = old.RACKS[rack]
    before, predictions = old.experiment(rig, settings)
    measured, pins = old.experiment(rig, wiring(case, order))
    pairs = [(x, y) for x in old.WORDS for y in old.WORDS if x < y and predictions[x] == predictions[y]]
    if len(pairs) != 8 or len(set(predictions.values())) != 8:
        raise ValueError("Expected eight indistinguishable pairs")
    if case not in SEALED and len(set(pins.values())) != 16:
        raise ValueError("The four internal signals must be independent")
    rivals = tuple(x for x in old.WORDS if predictions[x] == before)
    valid, = old.old.solutions(rig, "native")
    if len(rivals) != 2 or valid[4:] not in rivals or pins[valid[4:]] != measured:
        raise ValueError("Bad calibration")
    return pairs, pins, rivals, measured


@lru_cache(maxsize=None)
def evaluate(case, order, expr):
    rule = abstract(case, order, expr)
    pairs, pins, rivals, measured = simulator(case, order)
    table = {x: read(expr, v) for x, v in pins.items()}
    count = sum(table[x] != table[y] for x, y in pairs)
    if (count == 8) != invariant(rule):
        raise ValueError("Disagreement between physical simulation and representation")
    return dict(rule=rule, separated=count, complete=count == 8,
                forecasts={x: table[x] for x in rivals}, observed=read(expr, measured),
                truth_table="".join(str(table[x]) for x in old.WORDS))

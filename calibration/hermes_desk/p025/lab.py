"""Synthetic six-channel transducers with two hidden banks and four relative clock phases."""
from functools import lru_cache
from itertools import combinations, permutations, product

PINS = "ABCDEF"
MODES = "WXYZ"
OPS = {"R": 1, "X": 2, "P": 3, "M": 3, "S": 3}
FORMS = tuple(op + "".join(pins) for op, size in OPS.items()
              for pins in (permutations if op == "S" else combinations)(PINS, size))
# Readout relation on two banks of three channels, in physical pin order.
# R reads the first, X the first two. The remaining channels carry background.
BANKS = {
    "dawn": ("RA", "RD", "ABCDEF"),
    "drift": ("RA", "XDE", "ACFDEB"),
    "relay": ("XAB", "XDE", "ABFDEC"),
    "current": ("PABC", "XDE", "ABCDEF"),
    "arc": ("MABC", "PDEF", "ABCDEF"),
    "shutter": ("SABC", "MDEF", "ABCDEF"),
    "tilt": ("XAC", "MBDF", "ACEBDF"),
    "echo": ("SDFB", "PAEC", "DFBAEC"),
}
SEALED = "sealed"
FAMILIES = (*BANKS, SEALED)
PHASES = (0, 1, 2, 3)
TRIPLES = tuple(map("".join, product("01", repeat=3)))


def bit(expr, raw):
    bits = [int(raw[PINS.index(i)]) for i in expr[1:]]
    if expr[0] == "R":
        return bits[0]
    if expr[0] in "XP":
        return sum(bits) % 2
    if expr[0] == "M":
        return int(sum(bits) >= 2)
    if expr[0] == "S":
        return bits[1] if bits[0] else bits[2]
    raise ValueError("Unknown operator")


def bucket(expr, pins, value):
    # Each bank maps a mode bit and two background bits to a triple.
    def signal(triple):
        wire = dict(zip(pins, triple, strict=True))
        return bit(expr, "".join(wire.get(k, "0") for k in PINS))
    choices = [s for s in TRIPLES if signal(s) == value]
    if len(choices) != 4 or not set(expr[1:]) <= set(pins):
        raise ValueError("Bad bank")
    return choices


@lru_cache(maxsize=None)
def panel(family, phase):
    if phase not in PHASES:
        raise ValueError("Bad clock phase")
    a, b, pins = BANKS["drift" if family == SEALED else family]
    rows = []
    for m, mode in enumerate(MODES):
        left = bucket(a, pins[:3], m // 2)
        right = bucket(b, pins[3:], 0 if family == SEALED else m % 2)
        for tick in range(4):
            channels = left[tick] + right[(tick + phase) % 4]
            raw = "".join(channels[pins.index(k)] for k in PINS)
            rows.append((raw, mode))
    return tuple(rows)


@lru_cache(maxsize=None)
def profile(expr, rows):
    """A coordinate must be constant within each mode and split the modes 2:2."""
    if expr not in FORMS:
        raise ValueError("Invalid expression")
    seen = {}
    for raw, mode in rows:
        value = bit(expr, raw)
        if mode in seen and seen[mode][0] != value:
            return None, f"{mode} differs on {seen[mode][1]} and {raw}"
        seen[mode] = (value, raw)
    signature = "".join(str(seen[m][0]) for m in MODES)
    if signature.count("1") != 2:
        return None, f"unbalanced {signature}"
    return signature, f"WXYZ={signature}"


def fit(proposals, rows):
    """First balanced coordinate and first complementary partition. Never refit."""
    found = []
    for role, expr in proposals:
        sig, _ = profile(expr, rows)
        if not sig:
            continue
        if not found:
            found.append((role, expr, sig))
        elif len(set(zip(found[0][2], sig))) == 4:
            found.append((role, expr, sig))
            break
    return tuple(found)


def predict(frozen, raw):
    if len(frozen) != 2:
        return None
    key = tuple(str(bit(expr, raw)) for _, expr, _ in frozen)
    return MODES[list(zip(frozen[0][2], frozen[1][2])).index(key)]

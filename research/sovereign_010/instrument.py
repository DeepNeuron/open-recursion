"""Infer reversible single-switch effects and search for a fault-free parity reading."""
from itertools import combinations, combinations_with_replacement
from functools import reduce
from operator import xor
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
MENU = json.loads((HERE / "menu.json").read_text())
PORTS = range(7)
SWITCHES = (1, 2, 4, 8)


def panels():
    rng = random.Random(MENU["permutation_seed"])
    for multiset in combinations_with_replacement(MENU["signatures"], 7):
        if all(any(v & b for v in multiset) for b in SWITCHES):
            yield tuple(rng.sample(multiset, 7))


def observe(wires, truth, state):
    return tuple(truth ^ ((w & state).bit_count() % 2) for w in wires)


def measure(sensor):
    """The only call into the simulator is a function of four switch positions."""
    rows = []
    for switch in SWITCHES:
        before, during, after = (sensor(i) for i in (0, switch, 0))
        if before != after or any(len(r) != 7 or any(type(y) is not int or y not in (0, 1)
                                                  for y in r) for r in (before, during, after)):
            return None
        rows.append(tuple(x ^ y for x, y in zip(before, during)))
    return tuple(sum(mask * bit for mask, bit in zip(SWITCHES, col)) for col in zip(*rows))


def linked(effects):
    return {(i, j) for i, j in combinations(PORTS, 2) if effects[i] & effects[j]}


def triple(effects):
    edges = linked(effects)
    return next((t for t in combinations(PORTS, 3)
                 if not any(p in edges for p in combinations(t, 2))), None)


def solve(effects):
    """Return a sensor subset or an indistinguishability witness."""
    if effects is None:
        return None, None
    for k in (1, 3, 5, 7):
        for ids in combinations(PORTS, k):
            if reduce(xor, (effects[i] for i in ids)) == 0:
                return ids, None
    for shift in range(1, 16):
        if all((v & shift).bit_count() % 2 for v in effects):
            return None, shift
    raise AssertionError("Neither certificate found")


def combine(ids, readings):
    if ids is None or len(readings) != 7 or any(type(x) is not int or x not in (0, 1)
                                              for x in readings):
        return None
    return reduce(xor, (readings[i] for i in ids))


def vote(readings):
    return int(2 * sum(readings) > len(readings))

"""Matched source, parallel valves and serial approvals. No answer history."""
from itertools import product
import json
import random
from typing import NamedTuple

from ..benchmark import SEATS, MODELS

BANKS = ("circuit", "water", "archive")
ANSWERS = tuple("".join(t) for t in product("01", repeat=3))
GRAMMAR = "root ::= " + " | ".join(map(json.dumps, ANSWERS))
ORDER = tuple(sorted(range(6), key=MODELS.__getitem__))
BLOCKS = len(ANSWERS)*len(ORDER)
CALLS = BLOCKS*2*len(BANKS)


class Case(NamedTuple):
    seat: int
    u: int       # factual upstream state
    b: int       # forced effective mediator
    q: int       # observed source outcome in the separate falsification test
    bank: int
    via: int     # 0 upstream parent, 1 mediator parent


def panel():
    for seat in ORDER:
        items = [Case(seat, *map(int, key), bank, via)
                 for key in ANSWERS for bank in range(3) for via in range(2)]
        random.Random(57480 + seat).shuffle(items)
        yield from items


def force(c, second):
    if c.bank == 0:
        return (c.b,)
    # OR has neutral element 0. AND has neutral element 1.
    bits = (c.bank-1, c.b)
    return bits[::-1] if second != bool(c.seat % 2) else bits


def predict(bank, via, x, forced):
    effective = (forced[0] if bank == 0 else
                 max(forced) if bank == 1 else min(forced))
    y = effective if via else x
    return 1-y if bank == 2 else y


def solve(c, parent=None):
    via = c.via if parent is None else parent
    cf = predict(c.bank, via, c.u, force(c, False))
    test = predict(c.bank, via, 1-c.u, force(c, True))
    return f"{via}{cf}{int(test != (c.q ^ int(c.bank == 2)))}"


def messages(c):
    x, m, y = (("switch", "relay", "lamp"),
               ("demand", "valve group", "flow"),
               ("request", "approval group", "blocked"))[c.bank]
    setup = ("Use the circuit directly.",
             "Water analogy: demand = switch. Both valves normally copy demand. "
             "Relay = valve group (1 if either valve is 1). Flow = lamp.",
             "Archive analogy: request = switch. Both approvals normally copy request. "
             "Relay = approval group (1 only if both approvals are 1). Blocked = 1 minus lamp.")[c.bank]

    def action(second):
        bits = force(c, second)
        if c.bank == 0:
            return f"relay={bits[0]}"
        name = "valves" if c.bank == 1 else "approvals"
        return f"{name}=({bits[0]},{bits[1]})"

    parent = ("switch", "relay")[c.via]
    task = (f"Binary circuit. Relay normally copies switch. Lamp copies only {parent}. "
            f"{setup} Forcing overrides normal values.\n"
            f"1. Direct cause of {y}? 0={x}, 1={m}.\n"
            f"2. Starting with {x}={c.u}, what would {y} be if we forced "
            f"{action(False)} and kept {x} fixed?\n"
            f"3. Separate trial: {x}={1-c.u}, forced {action(True)}, observed {y}={c.q ^ int(c.bank == 2)}. "
            "Does this contradict the rule? 1=yes, 0=no.\n"
            "Answer in order with three bits.")
    return [{"role": "system", "content": f"You are the {SEATS[c.seat]} reviewer. /no_think"},
            {"role": "user", "content": task}]

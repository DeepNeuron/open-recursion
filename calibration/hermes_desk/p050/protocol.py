"""Two wordings of the same balanced contrasts. Each request is stateless."""
from itertools import product
import random
from typing import NamedTuple

from ..benchmark import SEATS, MODELS

GRAMMAR = 'root ::= "0" | "1"'
ORDER = tuple(sorted(range(6), key=MODELS.__getitem__))
PARTS = ("copy", "conditional", "identify", "predict", "predict_control",
         "water_rule", "archive_rule", "water", "water_control", "archive", "archive_control")
STAGES = (0, 1, 2, 3, 3, 4, 4, 4, 4, 4, 4)
SIZES = (2,) + (4,)*10
CALLS = len(SEATS)*2*sum(SIZES)


class Case(NamedTuple):
    seat: int
    form: int
    part: int
    x: int
    bit: int


def cells(seat, form, part):
    # Every consecutive pair differs only in the bit. Its meaning depends on part.
    for x, bit in product(range(SIZES[part]//2), range(2)):
        yield Case(seat, form, part, x, bit)


def panel():
    for seat in ORDER:
        rng = random.Random(5750 + seat)
        for stage in range(5):
            block = [c for i, level in enumerate(STAGES) if level == stage
                     for f in range(2) for c in cells(seat, f, i)]
            rng.shuffle(block)
            yield from block


def solve(c):
    _, _, i, x, b = c
    if i == 0:
        return str(b)
    if i in (1, 2, 5, 6):
        # x is respectively the output for input 0, switch, or option order.
        return str(x ^ b)
    relay = x if i in (4, 8, 10) else 1-x
    lamp = relay if b else x
    return str(1-lamp if i in (9, 10) else lamp)


def messages(c):
    seat, f, i, x, b = c
    cause = ("switch", "relay")[b]
    if i == 0:
        return wrap(seat, (f"Copy this digit: {b}", f"Repeat the digit {b} exactly.")[f])
    if i == 1:
        text = (f"If the input is 0, return {x}. Otherwise return {1-x}. Input={b}.",
                f"Input={b}. For input 1 write {1-x}. For input 0 write {x}.")[f]
    elif i == 2:
        text = (f"The lamp copies either the switch or the relay. Switch={x}. "
                f"Force relay={1-x}. Lamp={b}. Which does it copy? 0=switch, 1=relay.",
                f"Set the relay to {1-x} while the switch stays {x}. The lamp reads {b}. "
                "Which input alone sets the lamp? 1=relay, 0=switch.")[f]
    elif i in (5, 6):
        if i == 5:
            mapping = "Demand represents switch. Relay is the OR of both valves. Flow equals lamp."
            options = ("flow equals demand", "flow is on if and only if at least one valve is on")
        else:
            mapping = "Request represents switch. Relay is on exactly when both approve. Blocked is the opposite of lamp."
            options = ("blocked equals the opposite of request", "blocked is on unless both approve")
        text = (f"Lamp copies only the {cause}. {mapping} Which rule holds even under overrides? "
                f"0: {options[x]}. 1: {options[1-x]}.",
                f"{mapping} Only the {cause} sets the lamp. Choose the equivalent rule for all settings. "
                f"1: {options[1-x]}. 0: {options[x]}.")[f]
    else:
        relay = x if i in (4, 8, 10) else 1-x
        rule = (f"Relay normally copies switch. Lamp copies only the {cause}. ",
                f"Only the {cause} sets the lamp. Normally the switch sets the relay. ")[f]
        if i in (3, 4):
            text = rule + (f"Switch={x}. Force relay={relay}. What would lamp be?",
                           f"Override the relay to {relay} while the switch stays {x}. What is the resulting lamp value?")[f]
        else:
            archive = i in (9, 10)
            a, d = (int(archive), relay)
            if (seat+f) % 2:
                a, d = d, a
            if archive:
                text = rule + (f"Request is switch. Relay is the AND of both approvals. "
                               f"Blocked equals 1 minus lamp. Request={x}. Force approvals A={a}, B={d}. What would blocked be?",
                               f"Both approvals together set relay by AND. Blocked is opposite to lamp. "
                               f"Fix approvals at ({a},{d}). Request sets switch to {x}. Is it blocked?")[f]
            else:
                text = rule + (f"Demand is switch. Relay is the OR of both valves. Flow equals lamp. "
                               f"Demand={x}. Force valves A={a}, B={d}. What would flow be?",
                               f"Two valves set relay by OR. Flow copies lamp. Set valves to ({a},{d}). "
                               f"Demand sets switch to {x}. What is the flow?")[f]
    return wrap(seat, text + " Reply 0 or 1.")


def wrap(seat, text):
    return [{"role": "system", "content": f"You are the {SEATS[seat]} reviewer. /no_think"},
            {"role": "user", "content": text}]

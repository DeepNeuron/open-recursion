"""One diagnostic per fresh request. Native stages precede all target work per role."""
from itertools import product
import random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS

BANKS = ("native", "reworded", "water", "archive")
TASKS = ("identify", "predict", "refute")
ORDER = tuple(sorted(range(6), key=MODELS.__getitem__))
GRAMMAR = 'root ::= "0" | "1"'
CALLS = 672


class Case(NamedTuple):
    seat: int
    x: int
    task: int   # 0 identify, 1 predict, 2/3 refute observation 0/1
    bank: int
    sham: int
    via: int    # 0 upstream, 1 mediator


def blocks():
    return product(range(6), range(2), range(4))


def panel():
    for seat in ORDER:
        rng = random.Random(57490 + seat)
        for banks in ((0,), (1,), (2, 3)):
            part = [Case(seat, x, task, bank, sham, via)
                    for x, task, bank, sham, via in product(range(2), range(4), banks,
                                                           range(2), range(2))
                    if not (task == 0 and sham)]
            rng.shuffle(part)
            yield from part


def pins(c):
    b = c.x if c.sham else 1-c.x
    if c.bank < 2:
        return (b,)
    pair = (c.bank-2, b)
    return pair[::-1] if c.seat % 2 else pair


def observed(c):
    return (c.task-2) ^ int(c.bank == 3)


def output(c):
    args = pins(c)
    group = (args[0] if c.bank < 2 else max(args) if c.bank == 2 else min(args))
    return (group if c.via else c.x) ^ int(c.bank == 3)


def solve(c):
    if c.task == 0:
        if c.sham:
            raise ValueError("parent is unidentifiable")
        return str(c.via)
    return str(output(c) if c.task == 1 else int(output(c) != observed(c)))


def messages(c):
    x, y = c.x, output(c)
    cause = ("switch", "relay")[c.via]
    if c.bank == 0:
        intro = "Relay normally copies switch. "
        fact = f"Switch={x}. Force relay={pins(c)[0]}. "
    elif c.bank == 1:
        intro = "Normally the switch sets the relay. "
        fact = f"Override the relay to {pins(c)[0]} while the switch stays {x}. "
    else:
        left, right = pins(c)
        intro = "Relay normally copies switch. "
        if c.bank == 2:
            fact = ("Water mapping: demand is switch. Relay is 1 if either valve is 1. "
                    f"Flow equals lamp. Demand={x}. Force valves A={left}, B={right}. ")
        else:
            fact = ("Archive mapping: request is switch. Relay is 1 only when both approvals are 1. "
                    f"Blocked equals 1 minus lamp. Request={x}. Force approvals A={left}, B={right}. ")
    noun = ("lamp", "lamp", "flow", "blocked")[c.bank]
    if c.task == 0:
        rule = ("Lamp copies either switch or relay. " if c.bank != 1
                else "Either the relay or the switch alone sets the lamp. ")
        query = (f"Observed {noun}={y}. Which input sets the lamp? 0=switch, 1=relay."
                 if c.bank != 1 else f"The lamp reads {y}. Which is its source? 1=relay, 0=switch.")
    else:
        rule = (f"Lamp copies only {cause}. " if c.bank != 1
                else f"Only the {cause} sets the lamp. ")
        if c.task == 1:
            query = (f"What would {noun} be?" if c.bank != 1 else "What is the resulting lamp value?")
        elif c.bank == 1:
            query = f"The lamp reads {observed(c)}. Is that impossible under the rule? 0=no, 1=yes."
        else:
            query = f"Observed {noun}={observed(c)}. Does this contradict the rule? 1=yes, 0=no."
    return [{"role": "system", "content": f"You are the {SEATS[c.seat]} reviewer. /no_think"},
            {"role": "user", "content": intro+rule+fact+query+" Reply 0 or 1."}]

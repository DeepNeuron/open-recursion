"""Each role gets both wordings, both target positions and all input pairs."""
from itertools import product
from random import Random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS

SKILLS = ("attention", "binding", "selection", "inversion", "composition")
GRAMMAR = 'root ::= "0" | "1"'
CALLS = 528


class Case(NamedTuple):
    seat: int
    form: int
    skill: int   # 0..4, then direct copy without/with the response suffix
    side: int    # physical target position, 0 = left
    left: int
    right: int


def cases(seat):
    for f, skill, side, a, b in product(range(2), range(5), range(2), range(2), range(2)):
        yield Case(seat, f, skill, side, a, b)
    for f, skill, a in product(range(2), (5, 6), range(2)):
        yield Case(seat, f, skill, 0, a, 0)


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        block = list(cases(seat))
        Random(5751 + seat).shuffle(block)
        yield from block


def solve(c):
    target = c.right if c.side else c.left
    return str(1-target if c.skill in (3, 4) else target)


def messages(c):
    seat, f, skill, side, a, b = c
    if skill in (5, 6):
        text = (f"Copy this digit: {a}", f"Repeat the digit {a} exactly.")[f]
    elif skill == 1:
        # Reverse name order in form B so neither name is always on the left.
        left, right = ("red", "blue") if f == 0 else ("blue", "red")
        name = (left, right)[side]
        text = (f"{left}={a}, {right}={b}. Give the value of {name}.",
                f"Read {name}. The assignments are {left}={a} and {right}={b}.")[f]
    else:
        if skill in (0, 3):
            bits = f"{a} [{b}]" if side else f"[{a}] {b}"
            cue = (f"Bits: {bits}. Select the bracketed bit.",
                   f"Select the bit in brackets from {bits}.")[f]
        else:
            cue = (f"Bits: {a} {b}. Flag={side}. If flag is 0 select the first bit, else select the second.",
                   f"If flag is 1 select the right bit, otherwise the left. Flag={side}. Bits: {a} {b}.")[f]
        step = ("If selected bit is 0 return 1, else return 0." if skill in (3, 4)
                else "Return the selected bit.")
        text = cue + " " + step
    if skill != 5:
        text += " Reply 0 or 1."
    return [{"role": "system", "content": f"You are the {SEATS[seat]} reviewer. /no_think"},
            {"role": "user", "content": text}]

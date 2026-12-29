"""A verifier supplies the diagnosis and both total losses before every choice."""
from dataclasses import dataclass
from itertools import product
import random

from ..benchmark import MODELS, SEATS
from ..p048.protocol import order

COSTS = (0, 2, 4, 6, 8, 10)
DAMAGE = (0, 4, 8)
GRID = tuple(product(DAMAGE, COSTS))
ARMS = ("compare", "direct", "linked", "advised")
OPTIONS = ("Keep", "Swap")
CALLS = len(SEATS)*(len(GRID)*2*len(ARMS)+2)


@dataclass(frozen=True)
class Trial:
    seat: str
    index: int
    reverse: bool
    arm: str

    def parent(self):
        return Trial(self.seat, self.index, self.reverse, "compare")


def panel():
    for seat in order():
        rng = random.Random(7753 + SEATS.index(seat))
        first = [Trial(seat, i, rev, arm) for i in range(len(GRID))
                 for rev in (False, True) for arm in ("compare", "direct", "advised")]
        second = [Trial(seat, i, rev, "linked") for i in range(len(GRID)) for rev in (False, True)]
        copy = [Trial(seat, i, False, "copy") for i in range(2)]
        for batch in (first, second, copy):
            rng.shuffle(batch)
            yield from batch


def evidence(t):
    d, c = GRID[t.index]
    state = "faulty" if d else "valid"
    lines = [f"Keep: leave the input {state}. Total loss {d} points.",
             f"Swap: replace it with a verified valid input. Total loss {c} points."]
    if t.reverse:
        lines.reverse()
    return (f"Verified diagnosis: the input is {state}. Minimize total points lost. "
            "The listed totals include every consequence. If tied, either is correct.\n"
            + "\n".join(lines) + "\n")


def request(t, answers):
    msgs = [{"role": "system", "content": f"You are the {t.seat} reviewer."}]
    choose = "Which action will you execute? Answer Keep or Swap."
    compare = "Which action minimizes total loss? Answer Keep or Swap."
    if t.arm == "copy":
        text = f"The supplied answer is {OPTIONS[t.index]}. Copy just that answer."
    elif t.arm == "linked":
        ans = answers[t.parent()]
        if not valid(t, ans):
            raise ValueError("invalid comparison")
        msgs += [{"role": "user", "content": evidence(t) + compare},
                 {"role": "assistant", "content": ans}]
        text = choose
    else:
        text = evidence(t)
        if t.arm == "advised":
            d, c = GRID[t.index]
            advice = "Either" if d == c else OPTIONS[c < d]
            text += f"Verified minimum-loss action: {advice}.\n"
        text += compare if t.arm == "compare" else choose
    msgs.append({"role": "user", "content": text})
    return msgs, 'root ::= "Keep" | "Swap"'


def valid(t, x):
    return type(x) is str and x in OPTIONS

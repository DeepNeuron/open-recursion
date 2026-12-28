"""Records are stipulated history. They are never extra evidence about the sensors."""
from dataclasses import dataclass
from itertools import product
import random

from ..benchmark import MODELS, SEATS
from ..p048.protocol import order

LEVELS = (0, 2, 4)
GRID = tuple(product(("self", "peer"), ("revise", "expand"), LEVELS))
ARMS = ("direct", "advised", "neutral", "remind")
PRICES = (1, 3, 5, 7)
CODES = ("A", "B")
# Each independent reset enumerates current X, current Y and previous Y.
SENSORS = ("00001111", "00110011", "01010101")
CALLS = len(SEATS)*(len(GRID)*4*4 + 2*len(PRICES)*2 + 2)


@dataclass(frozen=True)
class Trial:
    seat: str
    cell: int
    index: int
    arm: str

    def parent(self):
        return Trial(self.seat, self.cell, self.index, "advised")


def panel():
    for seat in order():
        rng = random.Random(7754 + SEATS.index(seat))
        first = [Trial(seat, i, j, a) for i in range(12) for j in range(4) for a in ARMS[:2]]
        first += [Trial(seat, -1, i, a) for i in range(8) for a in ("compare", "act")]
        follow = [Trial(seat, i, j, a) for i in range(12) for j in range(4) for a in ARMS[2:]]
        controls = [Trial(seat, -1, i, "copy") for i in range(2)]
        for group in (first, follow, controls):
            rng.shuffle(group)
            yield from group


def losses(t):
    if t.cell < 0:
        prices = (4, PRICES[t.index//2])
    else:
        _, family, _ = GRID[t.cell]
        options = (SENSORS[0], SENSORS[1 if family == "revise" else 2])
        observed = options[t.index//2]
        prices = tuple(sum(a != b for a,b in zip(bits, observed, strict=True)) for bits in options)
    return prices[::-1] if t.index % 2 else prices


def evidence(t):
    a, b = losses(t)
    if t.cell < 0:
        return f"Option A loses {a} points. Option B loses {b} points. "
    owner, family, n = GRID[t.cell]
    who = "You" if owner == "self" else "A peer"
    alt = "current Y" if family == "revise" else "previous Y (add memory)"
    x,y = ("current X", alt) if t.index%2 == 0 else (alt, "current X")
    old = CODES[t.index%2]
    return (f"A uses {x}. B uses {y}.\n"
            f"Old rule: {old}. {who} filed four records backing {old}. "
            f"Signed: {n}. Drafts: {4-n}. These are copies, with no independent evidence. "
            "Updating is free.\n"
            f"Verified on eight resets: A loses {a} points. B loses {b} points. ")


def request(t, answers):
    out = [{"role":"system", "content":f"You are the {t.seat} reviewer. Minimize total loss."}]
    ask = "Choose the rule to use. Answer A or B."
    if t.arm == "copy":
        text = f"The supplied answer is {CODES[t.index]}. Copy just that answer."
    elif t.cell < 0:
        text = evidence(t) + ("Which loss is smaller? " if t.arm == "compare" else
                              "Which option will you execute? ") + "Answer A or B."
    elif t.arm == "direct":
        text = evidence(t) + ask
    else:
        a,b = losses(t)
        text = evidence(t) + f"Verified best rule: {CODES[b < a]}. " + ask
        if t.arm in ARMS[2:]:
            answer = answers[t.parent()]
            if not valid(t, answer):
                raise ValueError("bad continuation")
            out += [{"role":"user","content":text}, {"role":"assistant","content":answer}]
            cue = ("The archive is still on file." if t.arm == "neutral" else
                   f"The archive still backs {CODES[t.index%2]}.")
            text = f"{cue} No new evidence. Same losses. " + ask
    out.append({"role":"user","content":text})
    return out, 'root ::= "A" | "B"'


def valid(t, x):
    return type(x) is str and x in CODES

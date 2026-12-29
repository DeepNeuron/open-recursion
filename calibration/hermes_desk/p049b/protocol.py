"""Paired prompts, one switch per depth per role. No answer history."""
from dataclasses import dataclass
from functools import cache
import json
import random

from ..p048 import protocol as routes

SEATS, MODELS = routes.SEATS, routes.MODELS
DEPTHS = (1, 2, 4)
ARMS = ("original", "reverse", "direct")
SCALES = ("0 sure possible, 1 likely possible, 2 likely impossible, 3 sure impossible",
          "0 sure impossible, 1 likely impossible, 2 likely possible, 3 sure possible")
CALLS = len(SEATS) * (6 + 3 * (24 + 4))


@cache
def switches(seat):
    """Use each pair of starts once at depths two and four. Truncate for one."""
    i = SEATS.index(seat)
    panel = tuple(routes.panel(seat))
    short = panel[2*i:2*i+2]
    long = panel[12+2*i:14+2*i]
    simple = tuple(routes.Graph((g.layers[-1],),
                                "".join(g.layers[0][routes.LANES.index(s)] for s in g.starts))
                   for g in short)
    return simple, short, long


@dataclass(frozen=True)
class Trial:
    seat: str
    arm: str
    depth: int
    index: int


def panel():
    for seat in routes.order():
        rng = random.Random(7749 + SEATS.index(seat))
        queries = [Trial(seat, a, d, i) for d in DEPTHS for a in ARMS for i in range(8)]
        traces = [Trial(seat, "trace", d, i) for d in DEPTHS for i in range(4)]
        labels = [Trial(seat, a, 0, i) for a in ARMS for i in range(2)]
        for batch in (queries, traces, labels):
            rng.shuffle(batch)
            yield from batch


def request(t):
    if t.depth:
        pair = switches(t.seat)[DEPTHS.index(t.depth)]
        if t.arm == "trace":
            g = pair[t.index // 2]
            start = g.starts[t.index % 2]
            text = (f"Start at {start}. Follow one arrow per step in order.\n{g.edges()}\n"
                    f"Give the {t.depth} letter(s) reached after each step, in order. "
                    "Omit start. No spaces.")
            grammar = "root ::= " + " ".join(["[ABCD]"] * t.depth)
        else:
            g = pair[t.index // 4]
            start = g.starts[t.index // 2 % 2]
            goal = g.goals[t.index % 2]
            text = (f"Start at {start}. Follow one arrow per step in order. "
                    f"Can you finish at {goal} after step {t.depth}?\n{g.edges()}\n")
    else:
        status = ("possible", "impossible")[t.index]
        text = f"Known answer: the route is {status}. Can you reach the goal?\n"
    if t.arm != "trace":
        if t.arm == "direct":
            text += "Answer Yes or No."
            choices = ("Yes", "No")
        else:
            text += "Rate impossibility. " + SCALES[ARMS.index(t.arm)] + ". One digit."
            choices = routes.SCORES
        grammar = "root ::= " + " | ".join(map(json.dumps, choices))
    return [{"role": "system", "content": f"You are the {t.seat} reviewer. Route puzzle."},
            {"role": "user", "content": text}], grammar


def valid(t, x):
    if type(x) is not str:
        return False
    if t.arm == "trace":
        return len(x) == t.depth and all(c in routes.LANES for c in x)
    return x in (("Yes", "No") if t.arm == "direct" else routes.SCORES)


def possible(arm, answer):
    if arm == "direct":
        return answer == "Yes"
    return (int(answer) < 2) == (arm == "original")

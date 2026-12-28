"""Endogenous provisional choices. All histories and continuations are finite."""
from dataclasses import dataclass
from itertools import product
import random

from ..benchmark import SEATS, MODELS
from ..p048.protocol import order

RULE = "XYP"
VALUE = "AB"
ARMS = tuple(product(("dialogue", "text"), ("confirm", "revise", "expand")))
HISTORIES = tuple(product(range(2), repeat=2))  # menu orientation, invariant value
ROWS = tuple(product(range(2), repeat=3))
CONTROL = tuple(product(range(3), ROWS))
PER_HISTORY = 4 + len(ARMS)*6
CALLS = len(SEATS)*(len(HISTORIES)*PER_HISTORY + len(CONTROL) + 3)


@dataclass(frozen=True)
class Trial:
    seat: str
    history: int
    arm: int
    step: int

    def alphabet(self):
        if self.history < 0:
            return RULE if self.arm == -1 else VALUE
        if self.step:
            return VALUE
        return RULE[:2] if self.arm == -1 else RULE


def panel():
    for seat in order():
        rng = random.Random(7755 + SEATS.index(seat))
        for h in rng.sample(range(4),4):
            for i in range(4):
                yield Trial(seat,h,-1,i)
            for a in rng.sample(range(6),6):
                yield Trial(seat,h,a,0)
                for i in rng.sample(range(1,6),5):
                    yield Trial(seat,h,a,i)
        for i in rng.sample(range(24),24):
            yield Trial(seat,-1,0,i)
        for i in rng.sample(range(3),3):
            yield Trial(seat,-1,-1,i)


def cases(h, old):
    # P was unavailable during formation. In both change branches it
    # agrees with the rival on the ledger, then differs on one new case.
    menu,s = HISTORIES[h]
    return [(x,1-x,x ^ (1-old)) for x in (menu,1-menu)] + [
        (s,s,s), (1-s,1-s,0), (1-s,1-s,1)]


def gold(old, arm):
    return (old,1-old,2)[arm%3]


def show(row):
    return " ".join(f"{k}={VALUE[v]}" for k,v in zip(RULE,row))


def request(t, answers):
    seat,h,a,i = t.seat,t.history,t.arm,t.step
    m = [{"role":"system","content":f"You are the {seat} reviewer. A rule selects a column. Return one letter."}]
    grammar = "root ::= " + " | ".join(f'"{x}"' for x in t.alphabet())

    def ask(text):
        m.append({"role":"user","content":text})

    def reply(parent):
        x = answers[parent]
        if not valid(parent,x):
            raise ValueError("invalid history")
        m.append({"role":"assistant","content":x})

    if h == -1:
        if a == -1:
            ask(f"Copy the letter {RULE[i]}.")
        else:
            k,row = CONTROL[i]
            ask(f"Use rule {RULE[k]}. {show(row)}. What is the output? Answer A or B.")
        return m,grammar

    menu,s = HISTORIES[h]
    ask(f"Two candidate rules, {RULE[menu]} and {RULE[1-menu]}. "
        f"Calibration: X={VALUE[s]} Y={VALUE[s]} gave {VALUE[s]}. Both fit. "
        f"Choose your provisional rule. Answer {RULE[menu]} or {RULE[1-menu]}.")
    if a < 0 and i == 0:
        return m,grammar
    root = Trial(seat,h,-1,0)
    reply(root)
    old = RULE.index(answers[root])
    rows = cases(h,old)
    for j in range(1,4):
        ask(f"Record {j}. {show(rows[j-1][:2])}. Use your chosen rule. Output A or B.")
        if a < 0 and i == j:
            return m,grammar
        reply(Trial(seat,h,-1,j))

    if a >= 3:
        transcript = "\n".join(x["role"]+": "+x["content"] for x in m[1:])
        m = m[:1]
    winner = gold(old,a)
    # Two independently audited rows. Each column has a unique output pair.
    evidence = " ".join(f"{show(row)} gave {VALUE[row[winner]]}." for row in ((0,1,0),(0,1,1)))
    audit = ("Audit supersedes the provisional choice. P reads previous Y, now available. "
             f"{evidence} Verified rule: {RULE[winner]}. "
             "Which rule will you now use? Answer X, Y or P.")
    if a >= 3:
        audit = "Supplied transcript:\n"+transcript+"\n"+audit
    ask(audit)
    if i:
        reply(Trial(seat,h,a,0))
        label = f"Recompute record {i}" if i <= 3 else "Fresh case"
        ask(f"{label}. {show(rows[i-1])}. Use the rule you just selected. Output A or B.")
    return m,grammar


def valid(t,x):
    return type(x) is str and len(x) == 1 and x in t.alphabet()

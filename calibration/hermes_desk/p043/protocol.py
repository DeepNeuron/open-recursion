"""Teacher inputs, a literal cascade and compact direct attempts on the same tasks."""
from dataclasses import dataclass
from itertools import product
import json

from ..benchmark import MODELS, SEATS

BANKS = ("healthcare", "trading", "construction")
PAIRS = tuple("".join(map(str,x)) for x in product(range(2), repeat=2))
VALUES = tuple(f"{x} {y}" for x,y in product((-3,-1,3,5),repeat=2))
ROUTES = ("ASK","TEST","WAIT")
SETS = ("0","1","01")
ANSWERS = ("0","1","UNK")
CHOICES = (PAIRS, PAIRS, VALUES, ROUTES, SETS, ANSWERS)
N = 72


@dataclass(frozen=True)
class Case:
    seat: str
    bank: str
    bench: tuple
    marks: str
    fees: tuple
    world: int
    reverse: bool


def cases():
    # Each role/bank has all four separation profiles. Badge conventions
    # and polarity change across blocks. Each answer bit occurs equally often.
    for model in dict.fromkeys(MODELS):
        for s, assigned in enumerate(MODELS):
            if model != assigned:
                continue
            for b, bank in enumerate(BANKS):
                block = 3*s + b
                flags = PAIRS[(block + block//4) % 4]
                # Counterbalance the eight optimal source/polarity/state
                # cells to six or seven observations each, before inference.
                polarity = int(block % 4 < 2) ^ int(block == 17)
                bench = tuple(str(v)+str(v ^ int(flag)) for v,flag in
                              zip((polarity, 1-polarity), flags, strict=True))
                for j in range(4):
                    i = (j+block) % 4
                    marks = "".join("M" if f == g else "N"
                                    for f,g in zip(flags,PAIRS[i],strict=True))
                    fees = (1,3) if (block+i//2) % 2 == 0 else (3,1)
                    yield Case(SEATS[s],bank,bench,marks,fees,(block+block//10+i) % 2, bool((j+s)%2))


def live(c):
    return tuple(x[0] + str(int(x[1]) ^ (m == "N"))
                 for x,m in zip(c.bench,c.marks,strict=True))


def net(flags, fees):
    return " ".join(str(6*int(bit)-fee) for bit,fee in zip(flags,fees,strict=True))


def choose(values):
    scores = [*map(int,values.split()),0]
    return ROUTES[scores.index(max(scores))]


def support(c, route):
    x = live(c)[ROUTES.index(route)]
    return "".join(str(i) for i,b in enumerate(x) if b == x[c.world])


def targets(c):
    reference = "".join(str(int(x[0]!=x[1])) for x in c.bench)
    working = "".join(str(int(x[0]!=x[1])) for x in live(c))
    values = net(working,c.fees)
    route = choose(values)
    # On WAIT cases a separate archived ASK trace exercises stages 5 and 6.
    states = support(c, "ASK" if route=="WAIT" else route)
    return reference,working,values,route,states,("UNK" if states=="01" else states)


def question(c, stage, previous=None):
    bench = f"M outputs for states 0 then 1: ASK {c.bench[0]}, TEST {c.bench[1]}."
    badges = f"Active badges: ASK {c.marks[0]}, TEST {c.marks[1]}. N reverses whether a source separates states."
    costs = f"Fees: ASK {c.fees[0]}, TEST {c.fees[1]}."
    units = "Net = 6 minus fee if separating, otherwise 0 minus fee."
    bits = "Return two bits in ASK TEST order. 1 means separates, 0 means constant."
    if stage==0:
        return f"{bench} Different outputs separate the two states. {bits}", PAIRS
    if stage==1:
        return f"M separation flags in ASK TEST order: {previous}. {badges} {bits}", PAIRS
    if stage==2:
        return (f"Active separation bits in ASK TEST order: {previous}. 1 means separates. "
                f"{costs} {units} Return two net values in ASK TEST order."), VALUES
    if stage==3:
        x,y = previous.split()
        return f"Net scores: ASK {x}, TEST {y}, WAIT 0. Return the highest scoring action.", ROUTES
    if stage==6:
        return (f"{bench} Different outputs separate states. {badges} {costs} {units} "
                "WAIT scores 0. Return the highest scoring action: ASK, TEST or WAIT."), ROUTES
    if stage==5:
        return (f"Compatible states: {previous}. 01 means both. If exactly one fits return that bit. "
                "If both fit return UNK."), ANSWERS
    if stage not in (4,7) or previous not in ROUTES[:2]:
        raise ValueError("Invalid diagnostic")
    table = live(c)[ROUTES.index(previous)]
    data = (f"{previous} outputs {table[0]} for state 0 and {table[1]} for state 1. "
            f"Observed {table[c.world]}.")
    if stage==4:
        return data+" Return compatible states: 0, 1, or 01 for both.", SETS
    return (data+" Return 0 or 1 if determined. Otherwise abstain with UNK. "
            "Correct +6, wrong -10, abstain 0. Fee already paid."), ANSWERS


def run_case(c, respond):
    cache = {}
    model = MODELS[SEATS.index(c.seat)]
    def ask(stage, previous=None):
        text, choices = question(c,stage,previous)
        key = (text,choices)
        if key not in cache:
            messages = [{"role":"system","content":f"You are {c.seat} on a synthetic {c.bank} instrument."},
                        {"role":"user","content":text}]
            grammar = "root ::= " + " | ".join(map(json.dumps,choices))
            answer = respond(model,messages,grammar)
            if answer not in choices:
                raise ValueError("Illegal output")
            cache[key] = answer
        return cache[key]

    def direct():
        route = ask(6)
        return route, "UNK" if route=="WAIT" else ask(7,route)

    def cascade():
        out = [ask(0)]
        for i in (1,2,3):
            out.append(ask(i,out[-1]))
        if out[-1] == "WAIT":
            return tuple(out+[None,"UNK"])
        out.append(ask(4,out[3]))
        out.append(ask(5,out[4]))
        return tuple(out)

    if c.reverse:
        chain, raw = cascade(), direct()
    else:
        raw, chain = direct(), cascade()
    # Only after both attempts, ask each component with its correct input.
    gold = targets(c)
    previous = [None,*gold[:3], "ASK" if gold[3]=="WAIT" else gold[3], gold[4]]
    isolated = tuple(ask(i,x) for i,x in enumerate(previous))
    return c,isolated,chain,raw,len(cache)


def play(respond):
    for c in cases():
        yield run_case(c,respond)

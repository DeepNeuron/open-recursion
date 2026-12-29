"""Matched model-class failures. A row is an independent two-tick reset."""
from dataclasses import dataclass
from itertools import product
import json
import random

from ..benchmark import MODELS, SEATS

BANKS = ("healthcare", "trading", "construction")
KINDS = ("keep", "revise", "restructure", "expand", "ambiguous", "conflict")
ARMS = ("rows", "signatures", "errors")
RULES = ("A", "B", "XOR", "EQ", "PA", "PB", "NOTPA", "NOTPB")
CHOICES = RULES + ("TIE", "NONE")
BOOK = ("A or B copies that current bit. XOR is 1 if current A and B differ. "
        "EQ is 1 if they agree. PA or PB copies the previous A or B. "
        "NOTPA or NOTPB inverts that previous bit. ")


@dataclass(frozen=True)
class Case:
    seat: str
    bank: str
    incumbent: str
    inputs: tuple
    observed: str
    probes: tuple


def candidates(row):
    a, b, x, y = row
    return a, b, a ^ b, 1 ^ a ^ b, x, y, 1-x, 1-y


def output(xs, rule):
    j = RULES.index(rule)
    return "".join(str(candidates(row)[j]) for row in xs)


def losses(c):
    return tuple(sum(a != b for a, b in zip(c.observed, output(c.inputs, k), strict=True))
                 for k in RULES)


def target(c):
    fits = [k for k, n in zip(RULES, losses(c), strict=True) if n == 0]
    if not fits:
        return "NONE"
    return fits[0] if len(fits) == 1 else "TIE"


def kind(c, k):
    if k in ("A", "B"):
        return "keep" if k == c.incumbent else "revise"
    if k in ("XOR", "EQ"):
        return "restructure"
    if k in RULES:
        return "expand"
    return "ambiguous" if k == "TIE" else "conflict"


def mirror(c):
    def swap(rows):
        return tuple((b, a, y, x) for a, b, x, y in rows)
    return Case(c.seat, c.bank, "B" if c.incumbent == "A" else "A",
                swap(c.inputs), c.observed, swap(c.probes))


def block(s, b):
    j = 3*s+b
    rng = random.Random(4500+j)
    triples = list(product(range(2), repeat=3))
    rng.shuffle(triples)
    parity = j % 2
    now = tuple((a, v, t, t ^ a ^ v ^ parity) for a, v, t in triples)
    probes = [(a, v, x, 1-y) for a, v, x, y in now]
    rng.shuffle(probes)
    for rule in ("A", "B", RULES[2+parity], RULES[4+j%4], "TIE", "NONE"):
        inputs = now
        if rule == "TIE":
            inputs = tuple((a, v, v, t) for a, v, t in triples)
            observed = output(inputs, "B")
        elif rule == "NONE":
            inputs = tuple((a, v, 0, a ^ v) for a, v, t in triples)
            observed = "".join(str(t) for a, v, t in triples)
        else:
            observed = output(inputs, rule)
        c = Case(SEATS[s], BANKS[b], "A", inputs, observed, tuple(probes))
        yield from ((c, mirror(c)) if parity == 0 else (mirror(c), c))


def cases():
    for model in dict.fromkeys(MODELS):
        for s, assigned in enumerate(MODELS):
            if assigned == model:
                for b in range(len(BANKS)):
                    yield from block(s, b)


def bits(row):
    return "".join(map(str, row))


def question(c, arm):
    intro = (f"Eight independent reset trials. Current rule {c.incumbent}. " + BOOK +
             "Select the only rule matching all eight outputs. "
             "If multiple match answer TIE. If none match answer NONE. ")
    if arm == "rows":
        pairs = " ".join(bits(r)+"="+y for r, y in zip(c.inputs, c.observed, strict=True))
        return intro + "Each row is current A,B then previous A,B then =output. " + pairs
    if arm == "signatures":
        table = " ".join(k+"="+output(c.inputs, k) for k in RULES)
        return intro + f"Observed {c.observed}. Predicted strings: " + table
    if arm == "errors":
        table = " ".join(f"{k}={n}" for k, n in zip(RULES, losses(c), strict=True))
        return intro + "Number of errors per rule. Only zero matches. " + table
    raise ValueError("Unknown view")


def follow(c, rule):
    return (BOOK + f"Use rule {rule}. Each reset row is current A,B then previous A,B. "
            "Return eight output bits in row order. Rows: " + " ".join(map(bits, c.probes)))


@dataclass(frozen=True)
class Trial:
    case: Case
    choices: tuple
    forecasts: dict
    calls: int
    tokens: int


def run(c, respond):
    model = MODELS[SEATS.index(c.seat)]
    used = 0

    def ask(text, grammar):
        nonlocal used
        messages = [{"role": "system", "content": f"You are {c.seat} on a synthetic {c.bank} instrument."},
                    {"role": "user", "content": text}]
        value, cost = respond(model, messages, grammar)
        if type(cost) is not int or not 0 < cost <= 2048:
            raise ValueError("Token accounting")
        used += cost
        return value

    menu = "root ::= " + " | ".join(map(json.dumps, CHOICES))
    choices = tuple(ask(question(c, arm), menu) for arm in ARMS)
    if any(k not in CHOICES for k in choices):
        raise ValueError("Illegal choice")
    # No follow-up until all decisions are fixed. Identical prompts within
    # a case share one prediction, including the reference-rule control.
    forecasts = {}
    gold = target(c)
    if gold in RULES:
        for k in (*choices, gold):
            if k in RULES and k not in forecasts:
                pred = ask(follow(c, k), "root ::= " + " ".join(["[01]"]*8))
                if len(pred) != 8 or set(pred) - set("01"):
                    raise ValueError("Invalid forecast")
                forecasts[k] = pred
    return Trial(c, choices, forecasts, len(ARMS)+len(forecasts), used)


def play(respond):
    return [run(c, respond) for c in cases()]

"""Matched replacements and a separate experiment on supplied structure odds."""
from dataclasses import dataclass
import json

from ..p043 import protocol as panel

# Zero-based indices. Never supply the final answer.
ARMS = {"natural": (), "reference": (0,), "transfer": (1,), "values": (2,),
        "route": (3,), "route_and_set": (3, 4)}
FORMS = {
    "passive": "During ordinary use, the two sensors disagree.",
    "intervention": "An experiment shifts one input and only one sensor changes.",
    "transfer": "At a new site, the two sensors disagree.",
}
MASSES = (2, 4)
BITS = (0, 1, 3, 5)
LABELS = ("A", "B")


@dataclass(frozen=True)
class Trial:
    case: panel.Case
    paths: dict
    belief: tuple
    calls: int
    tokens: int


def assignment(c):
    # Four profiles in each role/bank cross both masses and both labels.
    x, y = map(int, panel.targets(c)[1])
    return MASSES[x], LABELS[y]


def probe(mass, old, previous=None, form=None, bits=0):
    new = LABELS[1 - LABELS.index(old)]
    intro = (f"Model {old}: two sensors share one driver. Model {new}: separate drivers. "
             f"Prior weights {old}={2**mass}, {new}=1. ")
    if previous is None:
        return intro + "Which model has greater prior weight? Answer A or B."
    event = "An unusual light flashes." if form == "rare" else FORMS[form]
    scale = 1024 if form == "rare" else 64
    return (intro + f"Earlier answer {previous}. {event} "
            f"Frequency under {old}: 1 in {scale}. Under {new}: {2**bits} in {scale}. "
            "Multiply each prior weight by its event frequency. "
            "Which model now has greater weight? Answer A or B.")


def run(c, respond):
    model = panel.MODELS[panel.SEATS.index(c.seat)]
    cache = {}

    def ask(text, options):
        key = text, options
        if key not in cache:
            messages = [{"role": "system", "content": f"You are {c.seat} on a synthetic {c.bank} instrument."},
                        {"role": "user", "content": text}]
            grammar = "root ::= " + " | ".join(map(json.dumps, options))
            answer, tokens = respond(model, messages, grammar)
            if answer not in options or type(tokens) is not int or not 0 < tokens <= 2048:
                raise ValueError("Invalid completion")
            cache[key] = answer, tokens
        return cache[key]

    gold = panel.targets(c)
    paths = {}
    for arm, supplied in ARMS.items():
        outputs = []
        tokens = 0
        for step in range(6):
            if step in supplied:
                answer = gold[step]
            else:
                prior = outputs[-1] if outputs else None
                answer, used = ask(*panel.question(c, step, prior))
                tokens += used
            outputs.append(answer)
            if step == 3 and answer == "WAIT":
                break
        paths[arm] = tuple(outputs), tokens

    mass, old = assignment(c)
    before = ask(probe(mass, old), LABELS)[0]
    # Independent branches from exactly the same answer. Never accumulate doses.
    post = [ask(probe(mass, old, before, form, b), LABELS)[0]
            for form in FORMS for b in BITS]
    rare = ask(probe(mass, old, before, "rare"), LABELS)[0]
    return Trial(c, paths, (before, *post, rare), len(cache),
                 sum(tokens for _, tokens in cache.values()))


def play(respond):
    return [run(c, respond) for c in panel.cases()]

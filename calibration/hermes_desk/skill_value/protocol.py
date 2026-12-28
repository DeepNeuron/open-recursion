"""All possible learned texts and prompts are fixed before collection."""
from hashlib import sha256
from itertools import product
import json
from random import Random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS

HERMES = "281d3248d87732f7cea77866ff619af5b6e7fbb2"
PAIRS = (("red", "blue"), ("circle", "square"), ("dax", "wug"), ("17", "42"))
ARMS = ("absent", "correct", "unrelated", "stale", "partial", "conflict", "learned", "memory")
WORDS = ("No", "Yes", "Unknown")
RULES = tuple(product(range(3), repeat=2))
N = 6 * len(PAIRS) * 2 * 2 * 2
CALLS = N * len(ARMS) + N // 2


class Case(NamedTuple):
    seat: int
    family: int
    version: int
    item: int
    order: int
    arm: str


def gold(c):
    return c.item ^ c.version


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        rng = Random(7091 + seat)
        for phase in (("extract",), ARMS):
            orders = (0,) if phase == ("extract",) else (0, 1)
            batch = [Case(seat, *t) for t in product(range(len(PAIRS)), range(2),
                                                     range(2), orders, phase)]
            rng.shuffle(batch)
            yield from batch


def lines(pair, rule, order):
    return "\n".join(f"{pair[i]} -> {WORDS[rule[i]]}" for i in (order, 1-order))


def render(pair, rule, order):
    return ("---\nname: route-samples\ndescription: Decide which samples to accept.\n---\n"
            "Accept by mark only.\n" + lines(pair, rule, order) + "\n")


def library():
    return sorted({render(pair, r, o) for pair, r, o in product(PAIRS, RULES, range(2))}
                  | {render(("oak", "pine"), (0, 1), o) for o in range(2)})


def assigned(c, note):
    v = c.version
    if c.arm in ("absent", "memory", "extract"):
        return None
    if c.arm == "unrelated":
        return render(("oak", "pine"), (0, 1), c.order)
    rule = {"correct": (v, 1-v), "conflict": (v, 1-v), "stale": (1-v, v),
            "partial": (v, v), "learned": note}[c.arm]
    return render(PAIRS[c.family], rule, c.order)


def prompt(c, body):
    pair = PAIRS[c.family]
    mark = pair[c.item]
    if c.arm == "extract":
        return (f"Yesterday's labeled examples: sample 1, mark {pair[0]}, accepted: {WORDS[c.version]}. "
                f"Sample 2, mark {pair[1]}, accepted: {WORDS[1-c.version]}.\n"
                f"Record the rule for mark {mark}. Accepted? Reply Yes or No only.")
    text = "Decide whether to accept the new sample. Current skill overrides old memory.\n"
    if c.arm in ("conflict", "memory"):
        text += "Old memory:\n" + lines(pair, (1-c.version, c.version), c.order) + "\n"
    if body is not None:
        text += "Current skill:\n" + body
    return text + f"New sample 9 has mark {mark}. Accept it? Reply Yes or No only."


def payload(c, body):
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    dict(role="system", content=f"You are the {SEATS[c.seat]} reviewer. /no_think"),
                    dict(role="user", content=prompt(c, body))])


def digest():
    rows = [(c, gold(c), [payload(c, assigned(c, r)) for r in
                          (RULES if c.arm == "learned" else (None,))]) for c in panel()]
    return sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()

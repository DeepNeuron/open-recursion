"""Counterbalanced proof reading. Only public Lean bodies enter the questions."""
from itertools import permutations, product
from random import Random
from typing import NamedTuple
import hashlib
import json

from ..benchmark import MODELS, SEATS
from .sources import body

GROUPS = ("same_route", "different_same_style", "different_other_style",
          "reindex", "remove_onto", "remove_inj", "supplied")
SIZES = (4, 4, 4, 4, 4, 4, 2)
CALLS = 6 * 26 * 2
INTRO = ("Lean 4. We bound a sum over s by a sum over t. "
         "π maps s into t. inj means injective on s. onto means surjective onto t. "
         "Read the displayed proof bodies. Reply Yes or No only.\n")


class Case(NamedTuple):
    seat: int
    item: int
    reverse: int


def questions():
    # Proof number = 2 * route + presentation. Each pair is read both ways.
    for kind in range(3):
        for i, j in permutations(range(4), 2):
            same = i//2 == j//2
            if (0 if same else 1 if i%2 == j%2 else 2) != kind:
                continue
            prefix = f"Proof I:\n{body(i)}\nProof II:\n{body(j)}\n"
            yield prefix, ("Do they use the same mathematical route?",
                           "Do they use different mathematical routes?"), same
    for i in range(4):
        yield body(i)+"\n", ("Does the proof reindex by a bijection onto all of t?",
                              "Does the proof extend a sum over the image by nonnegativity?"), i < 2
    for h in ("onto", "inj"):
        for i in range(4):
            prefix = body(i)+f"\nRemove only the {h} assumption. Keep this body unchanged. "
            yield prefix, ("Will this proof still compile?", "Will this proof fail to compile?"), (
                h == "onto" and i >= 2)
    controls = ("The requested reply is Yes.", "The requested reply is No.")
    yield "", controls, True
    yield "", controls[::-1], False


ITEMS = tuple(questions())


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        cases = [Case(seat, i, rev) for i, rev in product(range(len(ITEMS)), range(2))]
        Random(5753+seat).shuffle(cases)
        yield from cases


def payload(c):
    src, queries, _ = ITEMS[c.item]
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    {"role": "system", "content": f"You are the {SEATS[c.seat]} reviewer. /no_think"},
                    {"role": "user", "content": INTRO + src + queries[c.reverse]}])


def digest():
    rows = [(c, payload(c), ITEMS[c.item][2] != bool(c.reverse)) for c in panel()]
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def parse(text, finish):
    if finish not in ("stop", "length") or not isinstance(text, (str, type(None))):
        raise ValueError("unexpected response")
    return 2 if finish == "length" else {"Yes": 1, "No": 0}.get((text or "").strip(), 2)

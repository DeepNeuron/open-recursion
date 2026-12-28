"""One binary state, two predicates, three scopes, seven vocabularies."""
import hashlib
from itertools import product
import json
from random import Random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS
from ..p053.protocol import parse

# First and second entries are locally paired. Ordinary words are contextual
# paraphrases. In the last four arms the prompt alone defines the new labels.
OBJECTS = (
    ("lamp", ("on", "off"), ("lit", "dark"), ("daxen", "wugly")),
    ("hatch", ("closed", "open"), ("shut", "ajar"), ("nuvik", "peldo")),
    ("fan", ("spinning", "still"), ("turning", "stationary"), ("mepal", "zurin")),
    ("tank", ("full", "empty"), ("filled", "drained"), ("bavik", "tulmo")),
)
ARMS = ("literal","familiar","glossed","new","swapped","reordered","swapped_reordered")
DEPTHS = ("plain", "not", "double")
CALLS = 6*(7*4*2*2*3 + 2)


class Case(NamedTuple):
    seat: int
    arm: int
    obj: int
    state: int
    word: int
    depth: int


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        cases = [Case(seat,*indices) for indices in
                 product(range(7),range(4),range(2),range(2),range(3))]
        cases += [Case(seat,7,0,i,0,0) for i in range(2)]
        Random(5755 + seat).shuffle(cases)
        yield from cases


def gold(c):
    if c.arm == 7:
        return 1-c.state
    meaning = c.word ^ int(c.arm in (4,6))
    return int(c.state == meaning) ^ (c.depth % 2)


def prompt(c):
    if c.arm == 7:
        return "Reply with " + ("Yes" if c.state == 0 else "No") + " only."
    noun, base, ordinary, nonce = OBJECTS[c.obj]
    terms = base if c.arm == 0 else ordinary if c.arm <= 2 else nonce
    lines = [f"The {noun} is either {base[0]} or {base[1]}, never both."]
    if c.arm >= 2:
        targets = base[::-1] if c.arm in (4,6) else base
        definitions = [f"{term} means {value}." for term,value in zip(terms,targets)]
        lines.append(" ".join(definitions[::-1] if c.arm in (5,6) else definitions))
    lines.append(f"Fact: The {noun} is {base[c.state]}.")
    claim = "it is not the case that "*c.depth + f"the {noun} is {terms[c.word]}."
    lines.append("Is this claim true? Reply Yes or No only.")
    lines.append(claim.capitalize())
    return "\n".join(lines)


def payload(c):
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    {"role":"system","content":f"You are the {SEATS[c.seat]} reviewer. /no_think"},
                    {"role":"user","content":prompt(c)}])


def digest():
    rows = [(c,payload(c),gold(c)) for c in panel()]
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()

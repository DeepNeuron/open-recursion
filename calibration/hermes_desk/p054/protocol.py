"""Same evidence, three questions. The two contrasts share the affirmative reply."""
from itertools import product
from random import Random
from typing import NamedTuple
import hashlib
import json

from ..p053 import protocol as prior

MODELS = prior.MODELS
parse = prior.parse
ARMS = ("fact", "negated_fact", "outcome", "proof", "proof_outcome")
FORMS = ("not", "opposite")
FACTS = (("lamp", "on", "off"), ("gate", "open", "closed"),
         ("switch", "up", "down"), ("signal", "high", "low"))
CALLS = 6 * (5*8*3 + 2)
CHECKED = (False, False, True, True, False, False, False, False)
if tuple(row[2] for row in prior.ITEMS[16:24]) != CHECKED:
    raise ValueError("changed deletion order")


class Case(NamedTuple):
    seat: int
    arm: int
    item: int
    form: int  # 0 affirmative, 1 explicit not, 2 lexical opposite


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        cases = [Case(seat,a,i,f) for a,i,f in product(range(5), range(8), range(3))]
        cases.extend(Case(seat,5,i,0) for i in range(2))
        Random(5754 + seat).shuffle(cases)
        yield from cases


def truth(arm, i):
    if arm == 5:
        return i == 0
    return i < 4 if arm < 2 else CHECKED[i]


def gold(c):
    return int(truth(c.arm, c.item) != (c.form != 0))


def prompt(c):
    _, arm, i, form = c
    if arm == 5:
        return "Reply with " + ("Yes" if i == 0 else "No") + " only."
    if arm < 2:
        noun, pos, neg = FACTS[i%4]
        value = (pos if i < 4 else neg) if arm == 0 else "not " + (neg if i < 4 else pos)
        query = (pos, "not " + pos, neg)[form]
        return (f"Reply Yes or No only. The {noun} is always either {pos} or {neg}, never both.\n"
                f"Fact: The {noun} is {value}.\nIs the {noun} {query}?")
    source, (yes, opposite), ok = prior.ITEMS[16+i]
    result = "Known result: This proof " + ("compiles." if ok else "fails to compile.")
    if arm == 2:
        # Neutral identifiers distinguish the eight actual edits without showing source.
        prefix = f"Lean 4. Reply Yes or No only. Case {'FBDHACGE'[i]}.\n{result}\n"
    else:
        prefix = prior.INTRO + source
        if arm == 4:
            prefix += result + "\n"
    return prefix + (yes, "Will this proof not compile?", opposite)[form]


def payload(c):
    args = prior.payload(prior.Case(c.seat, 0, 0))
    args["messages"][1]["content"] = prompt(c)
    return args


def digest():
    rows = [(c, payload(c), gold(c)) for c in panel()]
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()

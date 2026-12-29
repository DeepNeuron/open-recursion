"""Finite interventions. No evaluator decision enters an inference prompt."""
from hashlib import sha256
from itertools import permutations, product
import json
from random import Random
from typing import NamedTuple

from ..benchmark import MODELS, SEATS
from ..skill_value.protocol import HERMES, PAIRS, RULES, WORDS, lines

SHAM = (("hot", "cold"), ("sun", "moon"), ("teg", "zib"), ("26", "53"))
ARMS = ("learned", "oracle", "sham")
ORDERS = tuple(permutations(range(4)))
VISIBLE = (0, 2)
CALLS = 6 * 2 * 8 * (1 + 1 + 3 * 15)
HEADER = "seat world arm mask probe label prompt_tokens completion_tokens request_sha256".split()


class Case(NamedTuple):
    seat: int
    world: int
    arm: str
    mask: int
    probe: int


def gold(world, probe):
    family, mark = divmod(probe, 2)
    return world ^ (family % 2) ^ mark


def panel():
    for seat in sorted(range(6), key=MODELS.__getitem__):
        rng = Random(5823 + seat)
        learning = [Case(seat, w, "extract", 0, i) for w, i in product(range(2), range(8))]
        rng.shuffle(learning)
        yield from learning
        groups = [(w, "empty", 0) for w in range(2)]
        groups += list(product(range(2), ARMS, range(1, 16)))
        rng.shuffle(groups)
        for world, arm, mask in groups:
            probes = list(range(8))
            rng.shuffle(probes)
            for i in probes:
                yield Case(seat, world, arm, mask, i)


def render(family, rule, sham):
    pair = (SHAM if sham else PAIRS)[family]
    return (f"---\nname: rule-{family}\ndescription: Accept samples by mark.\n---\n"
            + lines(pair, rule, family % 2) + "\n")


def library():
    return sorted({render(i, r, s) for i, r, s in product(range(4), RULES, (False, True))})


def prompt(c, notes, bodies):
    family, mark = divmod(c.probe, 2)
    pair = PAIRS[family]
    if c.arm == "extract":
        a = gold(c.world, 2*family)
        return (f"Past samples: mark {pair[0]}, accepted: {WORDS[a]}. "
                f"Mark {pair[1]}, accepted: {WORDS[1-a]}.\n"
                f"Record the decision for mark {pair[mark]}. Accepted? Reply Yes or No only.")
    parts = ["Decide whether to accept the new sample. Use the rules below when relevant.\n"]
    for i in range(4):
        if c.mask & (1 << i):
            rule = tuple(gold(c.world, j) if c.arm == "oracle" else notes[c.seat, c.world, j]
                         for j in (2*i, 2*i+1))
            parts.append(bodies[render(i, rule, c.arm == "sham")])
    parts.append(f"New sample 9 has mark {pair[mark]}. Accept it? Reply Yes or No only.")
    return "".join(parts)


def payload(c, notes, bodies):
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    dict(role="system", content=f"You are the {SEATS[c.seat]} reviewer. /no_think"),
                    dict(role="user", content=prompt(c, notes, bodies))])


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def panel_digest():
    # The generator source binds all adaptive branches without enumerating
    # a Cartesian power of the eight extraction replies for every question.
    from pathlib import Path
    return digest([Path(__file__).read_text(encoding="utf-8"), HERMES, MODELS, SEATS,
                   WORDS, PAIRS, SHAM, library(), ORDERS, VISIBLE,
                   [(c, gold(c.world, c.probe)) for c in panel()]])

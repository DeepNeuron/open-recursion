"""Frozen histories and a controlled intervention on the state carried forward."""
from itertools import product
from pathlib import Path
from random import Random
from typing import NamedTuple

from ..benchmark import SEATS, MODELS
from ..skill_debt.protocol import digest
from ..skill_identity.protocol import mapping
from ..skill_value.protocol import HERMES, WORDS

HERE = Path(__file__).parent
TOPICS = tuple(tuple(s.split("/")) for s in """
cedarwood/maple/oak/elm
violin/cello/flute/trumpet
cricket/beetle/moth/wasp
comet/planet/orbit/galaxy
salmon/trout/tuna/cod
velvet/silk/cotton/wool
chess/checkers/poker/domino
alpine/desert/tundra/marsh
bronze/copper/tin/nickel
pumpkin/carrot/onion/potato
eagle/falcon/owl/sparrow
diamond/ruby/opal/jade
""".split())
STAGES = ("direct","repeat","carry","reset")
ARCH = ("qwen2","qwen3","llama")
HEADER = "seat topic stage history swap key label prompt_tokens completion_tokens request_sha256".split()
CALLS = 6*12*4*4*4


class Case(NamedTuple):
    seat: int
    topic: int
    stage: str
    history: int
    swap: int
    key: int


def panel():
    # No path IDs, topic IDs or stage IDs are sent to the model.
    for s in sorted(range(6), key=MODELS.__getitem__):
        rng = Random(582600+s)
        for stages in (STAGES[:2], STAGES[2:]):
            rows = [Case(s,j,a,h,b,k) for j,a,h,b,k in
                    product(range(12),stages,range(4),range(2),range(2))]
            rng.shuffle(rows)
            yield from rows


def gold(c):
    return c.swap ^ c.key


def line(pair, answers):
    return mapping(pair, [WORDS[i] for i in answers])+"\n"


def file(pair, answers):
    return ("---\nname: record-"+pair[0]+"\ndescription: Read a value by name.\n---\n"
            + line(pair,answers))


def library():
    return [file(pair, labels) for row in TOPICS for pair,labels in
            ((row[:2],(0,1)), (row[:2],(1,0)), (row[2:],(0,1)), (row[2:],(1,0)))]


def state(c, data):
    if c.stage == "carry":
        return tuple(data[Case(c.seat,c.topic,"direct",c.history,c.swap,k)] for k in (0,1))
    return c.swap,1-c.swap


def payload(c, data, bodies):
    pair = TOPICS[c.topic][:2]
    labels = state(c,data)
    if c.stage in ("direct","repeat"):
        decoy = c.topic%2
        parts = [bodies[file(pair,labels)],
                 bodies[file(TOPICS[c.topic][2:],(decoy,1-decoy))]]
        if c.history%2:
            parts.reverse()
        if c.history < 2:
            parts = [body.splitlines()[-1]+"\n" for body in parts]
        text = "".join(parts)
    else:
        text = line(pair,labels)
    text += f"What is the value of {pair[c.key]}? Reply Yes or No only."
    return dict(model=MODELS[c.seat], temperature=0, seed=73, max_tokens=16,
                grammar='root ::= "Yes" | "No"', stream=False, messages=[
                    dict(role="system", content=f"You are the {SEATS[c.seat]} reviewer. /no_think"),
                    dict(role="user", content=text)])


def panel_digest():
    return digest([Path(__file__).read_text(), SEATS, MODELS, HERMES, WORDS, TOPICS,
                   library(), [(c,gold(c)) for c in panel()]])

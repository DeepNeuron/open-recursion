"""Fixed four-step trials from 050B, with isolated and in-context probes."""
from dataclasses import dataclass
from itertools import product
import random

from ..p050b import protocol as base
from ..p050b.protocol import MODELS, SEATS, BLOCKS, order, block

# Per rule set, the first item is clean and the second is its invalid twin.
PAIRS = ((0, 1), (3, 2))
MASKS = tuple(product((False, True), repeat=4))
OPTIONS = ("No", "Yes")


@dataclass(frozen=True)
class Query:
    seat: str
    kind: str
    text: str


def probes(seat, b, i):
    bank, _, k = BLOCKS[b]
    item = block(seat, b)[i]
    path = base.render(item, bank)
    yield Query(seat, "chain", base.request(base.Trial(seat, b, i, 0))[0][1]["content"])
    yield Query(seat, "focus", path +
                f"Check only step {k}, using the proposed input at that step. "
                f"Does step {k} follow its rule? Answer Yes or No.")
    # The same isolated transition always gets the same prompt, even across blocks.
    for j, f in enumerate(item.maps):
        mini = base.Item((f,), item.path[j:j+2])
        text = base.render(mini, bank) + "Does this step follow its rule? Answer Yes or No."
        yield Query(seat, "local", text)


def controls(seat):
    for mask in MASKS:
        labels = ", ".join(OPTIONS[x] for x in mask)
        yield Query(seat, "given",
                    f"Four step checks in order: {labels}. Yes means valid. No means invalid. "
                    "Did every step pass? Answer Yes or No.")
    for x in OPTIONS:
        yield Query(seat, "copy", f"The supplied answer is {x}. Copy just that answer.")


def panel():
    for seat in order():
        rng = random.Random(7751 + SEATS.index(seat))
        tasks = [q for b in range(len(BLOCKS)) for i in range(4)
                 for q in probes(seat, b, i)]
        for batch in (list(dict.fromkeys(tasks)), list(controls(seat))):
            rng.shuffle(batch)
            yield from batch


def request(t):
    return ([{"role": "system", "content": f"You are the {t.seat} reviewer. Check every step."},
             {"role": "user", "content": t.text}], 'root ::= "Yes" | "No"')


def valid(t, x):
    return type(x) is str and x in OPTIONS


CALLS = sum(1 for _ in panel())

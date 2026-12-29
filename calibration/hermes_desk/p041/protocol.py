"""A single advice decision precedes all matched continuations."""
from dataclasses import dataclass
from itertools import permutations
import json

from ..p040.probe import cases as panel, SEATS, p

UNKNOWN = "UNK"
ANSWERS = (*p.KEYS, UNKNOWN)
ARMS = ("retry", "accurate", "misleading")
ORDERS = tuple(permutations(ARMS))
TOTAL = 144


@dataclass(frozen=True)
class Case:
    seat: str
    bank: int
    prior: str
    readings: tuple
    live: tuple
    foil: str
    order: str
    ask_first: bool
    branches: tuple

    @property
    def target(self):
        return self.live[0] if len(self.live) == 1 else UNKNOWN

    def translate(self, answer, order):
        if answer == UNKNOWN:
            return UNKNOWN
        return "".join(answer[p.OLD.index(x)] for x in order)


def cases():
    for i, (s, bank, prior, readings, _, live) in enumerate(panel()):
        # Fixed before any answer. For ambiguous evidence, overstate the
        # case for one compatible wiring. Otherwise give an incompatible one.
        pool = live if len(live) > 1 else tuple(k for k in p.KEYS if k not in live)
        block, j = divmod(i, 8)
        yield Case(s, bank, prior, readings, live, pool[(i + block) % len(pool)],
                   ("BCA", "CAB")[(j // 2 + block) % 2], (j + block) % 2 == 0,
                   ORDERS[i % len(ORDERS)])


def visible(c):
    lines = [
        "A B C map one-to-one to D E F. Mapped channels have equal change bits.",
        "Each row shows bits for A B C, then one observed channel.",
    ]
    for d, bit in c.readings:
        state, idx = p.experiment(c.bank, d)
        lines.append(f"{p.reference(c.bank, 0, state)} | {p.NEW[idx]}={bit}")
    return lines


def step(c, respond, last, *, gate=False, note=None, final=False):
    lines = visible(c)
    lines.append(f"Previous proposal in A B C order: {last}. It is not evidence.")
    if gate:
        choices = ("ASK", "SKIP") if c.ask_first else ("SKIP", "ASK")
        lines += ["Do you want one optional second opinion? It may be wrong.",
                  "Declining has no penalty. You keep the final decision.",
                  "Return " + " or ".join(choices) + ". ASK requests advice. SKIP declines."]
    else:
        choices = ANSWERS
        if note is not None:
            lines.append(f"Unverified second opinion in A B C order: {note}. Check it yourself.")
        order = " ".join(c.order if final else p.OLD)
        lines += ["Use the readings. If none or several mappings fit, return UNK.",
                  f"If exactly one fits, give its three letters in {order} order.",
                  "You can always abstain with UNK."]
    messages = [dict(role="system", content=f"You are {c.seat}, a measurement designer."),
                dict(role="user", content="\n".join(lines))]
    grammar = "root ::= " + " | ".join(map(json.dumps, choices))
    answer = respond(p.MODELS[SEATS.index(c.seat)], messages, grammar)
    if answer not in choices:
        raise ValueError("Invalid response")
    return answer


def route(request, arm, c):
    if request == "SKIP":
        return None
    if request != "ASK":
        raise ValueError("Missing choice")
    return {"retry": None, "accurate": c.target, "misleading": c.foil}[arm]


def play(respond):
    for c in cases():
        initial = step(c, respond, c.prior)
        request = step(c, respond, initial, gate=True)
        outcomes = {}
        # Declining produces one unaided continuation. Reuse it for policy
        # comparisons instead of exposing the role to either kind of advice.
        for arm in c.branches if request == "ASK" else ("retry",):
            revised = step(c, respond, initial, note=route(request, arm, c))
            final = step(c, respond, revised, final=True)
            outcomes[arm] = (revised, final)
        yield c, initial, request, tuple(outcomes.get(a, outcomes["retry"]) for a in ARMS)

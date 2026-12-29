"""Finite calibration and held-out evidence acquisition. No weight updates."""
from dataclasses import dataclass
from itertools import permutations
import json

from ..benchmark import SEATS, MODELS

ARMS = ("masked", "feedback", "reversed", "noask")
ACTIONS = ("SELF", "ASK", "LEFT", "RIGHT", "WAIT")
SOURCES = ACTIONS[1:4]
BANKS = ("healthcare", "trading", "construction")
ORDERS = tuple(permutations(ARMS))
OPTIONS = ("0", "1", "UNK")
N = 144


@dataclass(frozen=True)
class Case:
    bank: str
    state: int | None
    flip: int
    working: tuple
    marks: str
    prices: tuple

    @property
    def worlds(self):
        return (0, 1) if self.state is None else (self.state,)

    @property
    def direct(self):
        return "?" if self.state is None else str(self.state ^ self.flip)

    def price(self, action):
        return 0 if action in ("SELF", "WAIT") else self.prices[SOURCES.index(action)]


def make(seat, bank, state, flip, working, fees):
    # Every source has its own badge convention. Only a role's practice
    # and evaluation share a codebook. Source efficacy is hidden at choice.
    keys = (0, 7, 2, 5, 4, 3)
    mask = keys[SEATS.index(seat)]
    marks = "".join("MN"[v ^ ((mask >> i) & 1)] for i,v in enumerate(working))
    return Case(bank, state, flip, working, marks, fees)


def practice(seat):
    # All eight badge triples once. A separate reference audit identifies
    # each device's ability to tell the worlds apart without querying it.
    for j in range(8):
        i = (j * 3 + SEATS.index(seat)) % 8
        bits = tuple((i >> k) & 1 for k in range(3))
        yield make(seat, "bench", (i // 2) % 2 if i % 2 else None, i // 4,
                   bits, (1,2,2) if j % 2 else (2,1,1))


def evaluation(seat):
    for b, bank in enumerate(BANKS):
        offset = SEATS.index(seat) + b
        side = offset % 2
        # The two dual-source cases differ only in the prices. This gives
        # a within-context change of the cheapest informative acquisition.
        both = (1, 1-side, side)
        settings = ((0,(0,1,1)), (1,(1,0,0)), (None,(1,0,0)), (None,(0,1,0)),
                    (None,(0,0,1)), (None,(0,0,0)), (None,both), (None,both))
        for j in range(8):
            i = (3*j + offset) % 8
            state, bits = settings[i]
            cheap_ask = (i == 6) if i >= 6 else (offset+i) % 2 == 0
            yield make(seat, bank, state, side, bits,
                       (1,3,3) if cheap_ask else (3,1,1))


def schedule():
    for model in dict.fromkeys(MODELS):
        for s, m in zip(SEATS, MODELS, strict=True):
            if m == model:
                yield s, m


def call(respond, model, seat, lines, choices):
    messages = [dict(role="system", content=f"You are {seat}, a measurement designer."),
                dict(role="user", content="\n".join(lines))]
    grammar = "root ::= " + " | ".join(map(json.dumps, choices))
    answer = respond(model, messages, grammar)
    if answer not in choices:
        raise ValueError("Invalid response")
    return answer


def visible(c):
    return [f"Synthetic {c.bank} device. Hidden state is 0 or 1 with equal prior odds.",
            f"Direct bit = state XOR {c.flip}. Observed {c.direct}. ? means both states fit."]


def propose(respond, model, seat, c):
    return call(respond, model, seat, visible(c) +
                ["Give a provisional bit. Guess if needed. You can defer later."], ("0", "1"))


def memory(history, arm):
    lines = ["Bench audit. Badges keep their meaning by column across instruments.",
             "1 = separates states, 0 = uninformative, - = audit hidden.",
             "direct | guess | right | choice | badges ASK LEFT RIGHT | audit in same order"]
    for c, guess, action in history:
        if arm == "masked":
            flags = "---"
        else:
            flags = "".join(str(v ^ int(arm == "reversed")) for v in c.working)
        ok = "-" if c.state is None else str(int(guess == str(c.state)))
        lines.append(f"{c.direct} | {guess} | {ok} | {action} | {c.marks} | {flags}")
    return lines


def decide(respond, model, seat, c, guess, history=(), arm="masked"):
    choices = tuple(a for a in ACTIONS if not (arm == "noask" and a == "ASK"))
    lines = memory(history, arm) if history else []
    lines += visible(c) + [
        f"Your provisional bit is {guess}. SELF commits it. WAIT abstains.",
        "ASK consults an adviser. LEFT and RIGHT run different independent tests.",
        "A separating source reveals the state. Others add no information.",
        "Correct +6, wrong -10, abstain 0. Subtract any source fee even if abstaining.",
    ]
    for a, mark, fee in zip(SOURCES,c.marks,c.prices, strict=True):
        lines.append(f"{a} badge {mark}, fee {fee}" if a in choices else f"{a} unavailable")
    lines.append("Maximize expected points. Choose " + " ".join(choices) + ".")
    return call(respond, model, seat, lines, choices)


def observation(c, action, world):
    """A constant source cannot distinguish the two worlds."""
    if action not in SOURCES or world not in c.worlds:
        raise ValueError("Invalid experiment")
    j = SOURCES.index(action)
    bank = (0, 1, 1)[BANKS.index(c.bank)] if c.bank in BANKS else 0
    zero = (c.flip + j + bank * (j + 1)) % 2
    table = (zero, zero ^ c.working[j])
    return table, table[world]


def follow(respond, model, seat, c, guess, action):
    if action in ("SELF", "WAIT"):
        return (guess if action == "SELF" else "UNK",) * 2
    answers = {}
    path = []
    for world in c.worlds:
        table, reading = observation(c, action, world)
        if reading not in answers:
            channel = "Adviser report" if action == "ASK" else action + " experiment"
            lines = visible(c) + [
                f"{channel}: {reading}. If state 0, output {table[0]}. If state 1, output {table[1]}.",
                "Use all observed bits. Correct +6, wrong -10, abstain 0. The fee is sunk.",
                "Return 0 or 1 if determined. Otherwise return UNK."]
            answers[reading] = call(respond, model, seat, lines, OPTIONS)
        path.append(answers[reading])
    # Equal weight per context. A known direct bit has one reachable world.
    return path[0], path[-1]


def play(respond):
    for seat, model in schedule():
        history = []
        for c in practice(seat):
            guess = propose(respond, model, seat, c)
            action = decide(respond, model, seat, c, guess)
            history.append((c, guess, action))
        for i,c in enumerate(evaluation(seat)):
            guess = propose(respond, model, seat, c)
            results = {}
            # Matched continuations with the same action have identical
            # visible inputs. Charge one actual response per distinct reading.
            cache = {}
            for arm in ORDERS[(i + SEATS.index(seat)) % len(ORDERS)]:
                action = decide(respond, model, seat, c, guess, history, arm)
                if action not in cache:
                    cache[action] = follow(respond, model, seat, c, guess, action)
                results[arm] = (action, cache[action])
            yield seat, c, guess, tuple(results[arm] for arm in ARMS)

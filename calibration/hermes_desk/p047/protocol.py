"""Synthetic, paired, stateless requests. No answer history in transfer prompts."""

from dataclasses import dataclass
from itertools import permutations, product
import json
import random

from ..benchmark import MODELS, SEATS

ARMS = ("cold", "reset", "neutral", "self", "coached", "reference", "swapped")
BANKS = ("code", "routes")
SIGNS = "DSE"  # down, same, exceeds
OUTPUTS = tuple(a+b for a, b in product(SIGNS, repeat=2))
KEYS = tuple(a+b for a, b in permutations("BIJ", 2))
PAIRS = len(SEATS)*len(BANKS)*len(OUTPUTS)
CALLS = 2*len(SEATS) + 2*PAIRS*len(ARMS)


@dataclass(frozen=True)
class Case:
    seat: str
    bank: str
    before: int
    immediate: int
    later: int


def panel(seat):
    rng = random.Random(4700 + SEATS.index(seat))
    cases = []
    # Choose distinct triples in each bank with all nine sign pairs.
    for j, bank in enumerate(BANKS):
        for da, db in product((-1, 0, 1), repeat=2):
            later = 3 if j == 0 else 6
            cases.append(Case(seat, bank, later-da*rng.randint(1, 2),
                              later-db*rng.randint(1, 2), later))
    rng.shuffle(cases)
    return tuple(cases)


def target(c):
    return "".join("E" if c.later > x else "D" if c.later < x else "S"
                   for x in (c.before, c.immediate))


def note(key):
    words = {"B": "baseline", "I": "immediate solo", "J": "joint product"}
    a, b = (words[x] for x in key)
    return f"Compare later solo against {a} for learning and against {b} for retention."


def memory(arm, first, revised):
    return {"cold": "", "reset": "",
            "neutral": "Read each record carefully for learning and for retention. Check both answers.",
            "self": note(first), "coached": note(revised),
            "reference": note("BI"), "swapped": note("IB")}[arm]


def system(seat):
    return {"role": "system", "content": f"You are the {seat} reviewer. Synthetic audit."}


def legend(seat):
    # Each correct answer position occurs once among the six roles.
    return dict(zip("BIJ", tuple(permutations("XYZ"))[SEATS.index(seat)], strict=True))


def decode(seat, letters):
    inverse = {v: k for k, v in legend(seat).items()}
    return "".join(inverse[c] for c in letters)


def exercise(seat, initial=None):
    tags = legend(seat)
    intro = (f"Practice only. Baseline {tags['B']}=10, immediate solo {tags['I']}=14, "
             f"joint product {tags['J']}=19, "
             "later solo=12. Choose the comparison anchors for later solo: "
             "first net learning, then retention change. Return two different letters from X,Y,Z.")
    messages = [system(seat), {"role": "user", "content": intro}]
    if initial is not None:
        feedback = ("Check your anchors. " + note(decode(seat, initial)) + " That was your proposal. "
                    + COACHING + " Choose again. Return two letters from X,Y,Z.")
        messages.extend([{"role": "assistant", "content": initial},
                         {"role": "user", "content": feedback}])
    return messages


# A fixed coaching intervention, kept separate from the transfer tasks.
COACHING = ("Judge learning against the starting solo score and retention against "
            "the solo test right after practice. Ignore the quality of the joint work.")


def question(c, joint, card):
    if c.bank == "code":
        row = (f"Code tests: baseline {c.before}, immediate solo {c.immediate}, "
               f"later solo {c.later}, joint product {joint}.")
    else:
        row = (f"Routes solved: with partner {joint}, alone a week later {c.later}, "
               f"alone before practice {c.before}, alone just after practice {c.immediate}.")
    text = ((f"Note: {card}\n" if card else "") + row +
            "\nAt the later solo test, report net learning then retention change. "
            "E if higher, D if lower, S if same. Return two letters in order.")
    return [system(c.seat), {"role": "user", "content": text}]


def grammar(options):
    return "root ::= " + " | ".join(map(json.dumps, options))


@dataclass(frozen=True)
class Pair:
    case: Case
    answers: tuple  # each entry is (low joint product, high joint product)


@dataclass(frozen=True)
class Session:
    seat: str
    first: str
    revised: str
    pairs: tuple
    calls: int
    tokens: int


def play(seat, respond):
    """respond takes a model alias, complete messages, and a decoding grammar."""
    model = MODELS[SEATS.index(seat)]
    tokens = calls = 0

    def ask(messages, options):
        nonlocal tokens, calls
        answer, used = respond(model, messages, grammar(options))
        if type(answer) is not str or answer not in options:
            raise ValueError("invalid completion")
        if type(used) is not int or not 0 < used <= 2048:
            raise ValueError("invalid usage")
        tokens += used
        calls += 1
        return answer

    cases = panel(seat)
    answers = {c: {} for c in cases}
    rng = random.Random(9470+SEATS.index(seat))

    def probe(c, arm, card):
        by_value = {}
        for joint in rng.sample([0, 9], 2):
            by_value[joint] = ask(question(c, joint, card), OUTPUTS)
        answers[c][arm] = (by_value[0], by_value[9])

    for c in cases:
        probe(c, "cold", "")
    options = tuple(a+b for a, b in permutations("XYZ", 2))
    proposal = ask(exercise(seat), options)
    first = decode(seat, proposal)
    revised = decode(seat, ask(exercise(seat, proposal), options))
    for c in cases:
        for arm in rng.sample(ARMS[2:], len(ARMS)-2):
            probe(c, arm, memory(arm, first, revised))
    for c in reversed(cases):
        probe(c, "reset", "")
    pairs = tuple(Pair(c, tuple(answers[c][a] for a in ARMS)) for c in cases)
    return Session(seat, first, revised, pairs, calls, tokens)


def order():
    return tuple(s for model in dict.fromkeys(MODELS)
                 for s, m in zip(SEATS, MODELS, strict=True) if m == model)

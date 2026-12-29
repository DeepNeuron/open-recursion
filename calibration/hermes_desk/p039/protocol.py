"""Frozen active instrument panel. Model input is a function of visible history."""
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path

from ..benchmark import MODELS, SEATS

HERE = Path(__file__).resolve().parent
OLD, NEW = "ABC", "DEF"
KEYS = tuple(map("".join, permutations(NEW)))
ARMS = ("history", "ledger")
BUDGET = 3
# Eight states by three reference sensors. The final four states are never probed.
# Each menu permutes all (input pair, target channel) experiments.
BANKS = (
    ("healthcare", "000 100 010 001 001 100 110 111", "048156237", "101"),
    ("trading", "111 001 100 010 110 101 011 111", "705381462", "010"),
    ("construction", "101 111 011 100 011 010 111 100", "384207615", "110"),
)
HELD = tuple(combinations(range(4, 8), 2))
DIGITS = "123456789"


def reference(bank, u, v):
    states = BANKS[bank][1].split()
    return "".join(str(int(a != b)) for a, b in zip(states[u], states[v], strict=True))


def target(bank, key, state):
    _, rows, _, flips = BANKS[bank]
    raw = rows.split()[state]
    return "".join(str(int(raw[key.index(c)]) ^ int(flips[j])) for j, c in enumerate(NEW))


def experiment(bank, digit):
    index = int(BANKS[bank][2][DIGITS.index(digit)])
    return 1 + index // 3, index % 3


def read(bank, key, digit):
    v, j = experiment(bank, digit)
    return int(target(bank, key, 0)[j] != target(bank, key, v)[j])


def consistent(bank, history):
    return tuple(key for key in KEYS
                 if all(read(bank, key, d) == bit for d, bit in history))


def schedule():
    for model in dict.fromkeys(MODELS):
        for role, assigned in zip(SEATS, MODELS, strict=True):
            if model == assigned:
                for bank in range(len(BANKS)):
                    for arm in ARMS:
                        yield role, bank, arm


def job(role, bank, arm, history):
    live = consistent(bank, history)
    if not live or len(history) > BUDGET:
        raise ValueError("Unreachable history")
    done = len(live) == 1 or len(history) == BUDGET
    used = dict(history)
    if len(used) != len(history):
        raise ValueError("Repeated test")
    choices = KEYS if done else tuple(d for d in DIGITS if d not in used)
    lines = [
        f"Instrument: {BANKS[bank][0]}. Match old sensors ABC to new sensors DEF.",
        "The six possible mappings are DEF DFE EDF EFD FDE FED.",
        "Example: DFE means A maps to D, B to F, C to E.",
        "Each test compares two states. 1 means changed, 0 unchanged.",
        "The new sensor returns the bit of the old sensor it matches.",
        "Test number | old bits ABC | new sensor | result",
    ]
    for d in DIGITS:
        v, j = experiment(bank, d)
        lines.append(f"{d} | {reference(bank, 0, v)} | {NEW[j]} | {used.get(d, '?')}")
    if done:
        lines.append("Infer the mapping. Return three new letters in A B C order.")
    else:
        if arm == "ledger":
            lines.append("Remaining mappings: " + " ".join(live))
        lines.append(f"{BUDGET-len(history)} tests left. Pick one untried test that "
                     "divides the remaining mappings as evenly as possible. Return its number.")
    messages = [dict(role="system", content=f"You are {role}, an experiment designer."),
                dict(role="user", content="\n".join(lines))]
    grammar = "root ::= " + " | ".join(map(json.dumps, choices))
    code = "".join(d+str(bit) for d, bit in history) or "-"
    binding = sha256(json.dumps([messages, grammar], separators=(",", ":")).encode()).hexdigest()
    return (f"{role}/{bank}/{arm}/{code}", MODELS[SEATS.index(role)], binding), messages, grammar, choices


def play(ask):
    """One action per reachable history, shared by all indistinguishable worlds."""
    trees = {}
    for role, bank, arm in schedule():
        nodes = {}

        def visit(history):
            meta, messages, grammar, choices = job(role, bank, arm, history)
            answer = ask(meta, messages, grammar)
            if answer not in choices:
                raise ValueError("Illegal response")
            nodes[history] = answer
            if answer not in KEYS:
                for bit in (0, 1):
                    child = history + ((answer, bit),)
                    if consistent(bank, child):
                        visit(child)

        visit(())
        trees[role, bank, arm] = nodes
    return trees

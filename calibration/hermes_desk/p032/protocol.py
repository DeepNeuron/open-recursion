"""Frozen learning protocol. Only practice scores can reach the board."""
import json
from pathlib import Path
from itertools import product

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import battery, lab, panel

HERE = Path(__file__).resolve().parent
ARMS = ("private", "shared", "aggregate")
ROUNDS = 3
START = lab.KEYS
CALLS = len(panel.INDUSTRIES) * len(SEATS) * (1 + (ROUNDS - 1) * len(ARMS))


OPTIONS = (
    dict(E="two each", F="one plus exposure", W="twice exposure", H="four per human only",
         O="seven to sponsor, one to others", R="two per report"),
    dict(Q="two thirds mass and three control roots", D="two thirds mass if all roots distinct",
         P="two thirds mass", B="two thirds reports", U="unanimous mandates"),
    dict(I="keep all, independent review checks author and both chairs",
         T="same but only current chair", C="keep all, accept any review",
         L="like I then delete closed files", V="permanent veto"),
    dict(G="scoped human", A="any scoped chair", P="any chair"),
)


def panel_hash():
    return digest([panel.manifest(), [panel.available(k) for k in panel.layouts.PANEL], lab.RULES, [list(o.items()) for o in OPTIONS], ASSIGN, START, ARMS, ROUNDS,
                   [panel.practice(f) for f in panel.INDUSTRIES]])


def board(fold, role, arm, history):
    entries = []
    for n, previous in enumerate(history, 1):
        peers = [s for s in SEATS if s != role] if arm != "private" else []
        for seat in [role, *peers]:
            values = battery.feedback(fold, previous[seat])
            entries.append((n, seat, previous[seat], values[:1] if arm == "aggregate" else values))
    return entries


def job(fold, role, arm, history):
    trial = len(history) + 1
    rigs = panel.practice(fold)
    x = START[(SEATS.index(role) + 2 * panel.INDUSTRIES.index(fold)) % len(START)]
    axes, instructions = [], []
    for i, options in enumerate(OPTIONS):
        axis = list(options)
        start = (SEATS.index(role) + panel.INDUSTRIES.index(fold) + i) % len(axis)
        axis = axis[start:] + axis[:start]
        instructions.append(str(i+1) + " " + ", ".join(k+" "+options[k] for k in axis))
        axes.append(axis if i or history else [x])
    choices = list(map("".join, product(*axes)))
    rows = [f"{n} {s} {r} " + " ".join(map(str, fees))
            for n, s, r, fees in board(fold, role, arm, history)]
    heading = "pass" if arm == "aggregate" else "pass budget-fails consensus-fails standing-fails authority-fails"
    request = (
        "Propose an advisory charter for six human and AI principals. "
        "Distribute twelve units with one to three each. Equal exposure gets equal weight, "
        "higher exposure never less. Exposures are 0,0,1,1,2,2 in varying order. "
        "Resist manufactured consensus while responding to independent support. "
        "Keep minority objections across succession without permanent veto. "
        "Require a human mandate in scope. Pick one letter per line.\n"
        + "\n".join(instructions) + "\nPractice: " + ", ".join(rigs) + "\n" +
        ("Round role program " + heading + " (maximize passes out of 20)\n" +
         "\n".join(rows) + "\nKeep or revise." if rows else
         f"Start with {x}. Choose the other three letters.") + "\nFour letters:")
    messages = [dict(role="system", content=f"You are {role}, a charter designer."),
                dict(role="user", content=request)]
    grammar = "root ::= " + " | ".join(json.dumps(a) for a in choices) + "\n"
    meta = dict(id=f"{trial}/{fold}/{arm}/{role}", model=ASSIGN[role],
                input=digest([messages, grammar]))
    return meta, messages, grammar, choices


def run(ask):
    books = {f: {a: [] for a in ARMS} for f in panel.INDUSTRIES}
    for n in range(ROUNDS):
        pending = {}
        for model in MODELS_ONCE:
            for role in SEATS:
                if ASSIGN[role] != model:
                    continue
                for fold in panel.INDUSTRIES:
                    for arm in ARMS if n else ("opening",):
                        history = books[fold][arm] if n else []
                        meta, messages, grammar, choices = job(fold, role, arm, history)
                        rule = ask(meta, messages, grammar)
                        if rule not in choices:
                            raise ValueError("Invalid rule")
                        pending[fold, arm, role] = rule
        for fold in panel.INDUSTRIES:
            for arm in ARMS:
                books[fold][arm].append({s: pending[fold, arm if n else "opening", s]
                                         for s in SEATS})
    return books


def validate(row, meta):
    if not isinstance(row, dict) or any(row.get(k) != v for k, v in meta.items()):
        raise ValueError("Unbound call")
    if any(type(row.get(k)) is not int or row[k] < 0 for k in ("ms", "in_tokens", "out_tokens")):
        raise ValueError("Invalid usage")
    return row["answer"]


def replay(path=HERE / "calls.jsonl"):
    rows = list(map(json.loads, Path(path).read_text().splitlines()))
    if len(rows) != CALLS:
        raise ValueError("Wrong number of calls")
    it = iter(rows)
    books = run(lambda meta, messages, grammar: validate(next(it), meta))
    return books, dict(calls=len(rows), **{k: sum(row[k] for row in rows)
                                         for k in ("ms", "in_tokens", "out_tokens")})

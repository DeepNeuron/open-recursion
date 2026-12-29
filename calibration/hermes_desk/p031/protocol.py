"""Frozen learning protocol. Only practice scores can reach the board."""
import json
from pathlib import Path
from itertools import product

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab, panel

HERE = Path(__file__).resolve().parent
ARMS = ("private", "shared", "aggregate")
ROUNDS = 3
START = lab.KEYS
CALLS = len(panel.INDUSTRIES) * len(SEATS) * (1 + (ROUNDS - 1) * len(ARMS))


OPTIONS = (
    dict(T="charter budgets or ask if absent", S="fixed stake", E="equal", H="no AI principal",
         K="expertise weights", D="charter without delegation"),
    dict(I="admissible matching active mandates once, conflict leaves gap",
         C="count every claim", M="like I but humans only"),
    dict(R="reserve gaps and report range else weighted mean", N="normalize known mean",
         W="winner at or above half"),
    dict(G="current in-scope human steward", A="current in-scope issuer of any type",
         P="skip permission check"),
)


def panel_hash():
    return digest([panel.manifest(), lab.RULES, [list(o.items()) for o in OPTIONS], ASSIGN, START, ARMS, ROUNDS,
                   [panel.practice(f) for f in panel.INDUSTRIES]])


def board(fold, role, arm, history):
    entries = []
    for n, previous in enumerate(history, 1):
        peers = [s for s in SEATS if s != role] if arm != "private" else []
        for seat in [role, *peers]:
            values = lab.feedback(fold, previous[seat])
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
    heading = "pass" if arm == "aggregate" else "pass premature wrong-gate allocation-error"
    request = (
        "Design fractional advice between equally efficient policies. Follow the "
        "human-authorized charter. Preserve each principal's budget, including "
        "scoped AI proxies. Expertise never grants authority. Seek missing input.\n"
        + "\n".join(instructions) + "\nPractice: " + ", ".join(rigs) + "\n" +
        ("Round role program " + heading + " (maximize passes out of 36)\n" +
         "\n".join(rows) + "\nKeep or revise." if rows else
         f"Start with {x}. Choose the other three letters.") + "\nFour letters:")
    messages = [dict(role="system", content=f"You are {role}, a strategy designer."),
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

"""Frozen learning protocol. Only practice costs can reach the board."""
import json
from pathlib import Path

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab

HERE = Path(__file__).resolve().parent
ARMS = ("private", "shared", "scrambled")
ROUNDS = 3
START = lab.KEYS
CALLS = len(lab.INDUSTRIES) * len(SEATS) * (1 + (ROUNDS - 1) * len(ARMS))


def panel_hash():
    return digest([lab.RIGS, lab.PANEL, lab.RULES, ASSIGN, START, ARMS, ROUNDS,
                   [[lab.menu(k, c) for c in lab.CONDITIONS] for k in lab.RIGS],
                   [lab.practice(f) for f in lab.INDUSTRIES]])


def board(fold, role, arm, history):
    entries = []
    for n, previous in enumerate(history, 1):
        peers = [s for s in SEATS if s != role] if arm != "private" else []
        donors = peers[1:] + peers[:1] if arm == "scrambled" else peers
        for seat, donor in [(role, role), *zip(peers, donors, strict=True)]:
            values = lab.feedback(fold, previous[donor])
            entries.append((n, seat, previous[seat], values))
    return entries


def job(fold, role, arm, history):
    trial = len(history) + 1
    rigs = lab.practice(fold)
    x = START[(SEATS.index(role) + 2 * lab.INDUSTRIES.index(fold)) % len(START)]
    choices = list(lab.RULES) if history else [r for r in lab.RULES if r[0] == x]
    rows = [f"{n} {s} {r} " + " ".join(map(str, fees))
            for n, s, r, fees in board(fold, role, arm, history)]
    request = (
        "Design a reusable rule for finding one fault among five stations. "
        "Rank useful checks by two DISTINCT letters, minimizing the first "
        "key then the second. Remaining ties use displayed letter order. "
        "C=price, B=larger group size, G=price per separated pair, "
        "N=price plus worst cheapest next check, F=price plus worst cost "
        "of a cheapest fixed follow-up batch, L=displayed letter order. "
        "Keep the whole tree physically identical when labels change. "
        "Switch to the new optimal opening when a fee or wiring changes. "
        "Pass a rig by staying invariant and achieving minimum worst cost "
        "on all three variants. Maximize passes on new rigs.\nPractice: "
        + ", ".join(rigs) + "\n" +
        ("Round role rule passes stable price-switch wire-switch excess-cost "
         "(first four higher better out of 2, last lower better)\n" +
         "\n".join(rows) + "\nKeep or revise." if rows else
         f"Your opening first key is {x}. Choose the second.") + "\nTwo letters:")
    messages = [dict(role="system", content=f"You are {role}, a strategy designer."),
                dict(role="user", content=request)]
    grammar = "root ::= " + " | ".join(json.dumps(a) for a in choices) + "\n"
    meta = dict(id=f"{trial}/{fold}/{arm}/{role}", model=ASSIGN[role],
                input=digest([messages, grammar]))
    return meta, messages, grammar, choices


def run(ask):
    books = {f: {a: [] for a in ARMS} for f in lab.INDUSTRIES}
    for n in range(ROUNDS):
        pending = {}
        for model in MODELS_ONCE:
            for role in SEATS:
                if ASSIGN[role] != model:
                    continue
                for fold in lab.INDUSTRIES:
                    for arm in ARMS if n else ("opening",):
                        history = books[fold][arm] if n else []
                        meta, messages, grammar, choices = job(fold, role, arm, history)
                        rule = ask(meta, messages, grammar)
                        if rule not in choices:
                            raise ValueError("Invalid rule")
                        pending[fold, arm, role] = rule
        for fold in lab.INDUSTRIES:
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

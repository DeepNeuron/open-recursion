"""Frozen learning protocol. Only practice costs can reach the board."""
import json
from pathlib import Path

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab

HERE = Path(__file__).resolve().parent
ARMS = ("private", "shared", "anonymous")
ROUNDS = 3
START = lab.KEYS
CALLS = len(lab.INDUSTRIES) * len(SEATS) * (1 + (ROUNDS - 1) * len(ARMS))


def panel_hash():
    return digest([lab.RIGS, lab.FEES, lab.TARIFFS, lab.HELD, lab.RULES, ASSIGN, START, ARMS, ROUNDS,
                   [[lab.menu(k, c) for c in lab.TARIFFS] for k in lab.RIGS],
                   [lab.practice(f) for f in lab.INDUSTRIES]])


def board(fold, role, arm, history):
    entries = []
    for n, previous in enumerate(history, 1):
        peers = [s for s in SEATS if s != role] if arm != "private" else []
        for seat in [role, *peers]:
            values = lab.feedback(fold, previous[seat], arm == "anonymous")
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
        "Rank complete correct decision trees by two DISTINCT keys, minimizing "
        "the first then the second. W=worst case cost, T=total over cases, "
        "Q=sum of squared costs, S=cost range, D=total weighted by how often "
        "other stations share that case's readings across all checks. "
        "L=lexicographic order of check letters along paths in displayed "
        "station order. L also breaks any remaining ties. "
        "Pass by achieving BOTH minimum worst and minimum total cost "
        "under every renaming AND preserving each physical station's own "
        "cost. Different trees are fine. Maximize passes on new instruments.\nPractice: "
        + ", ".join(rigs) + "\n" +
        ("Round role rule passes efficient (higher better, each out of 4)\n" +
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

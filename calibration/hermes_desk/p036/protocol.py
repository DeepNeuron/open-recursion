"""Repair each 034 opening separately. No training or calls after a complete pass."""
import hashlib
import json
from pathlib import Path

from ..p034 import protocol as prior
from ..p034.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab

HERE = Path(__file__).resolve().parent
SOURCE = prior.HERE / "calls.jsonl"
ARMS = ("counts", "examples", "guarded")
ROUNDS = 3
LIMIT = len(ARMS)*ROUNDS*len(lab.LAYOUTS)*len(SEATS)
TASK = (
    "Repair a six-character disclosure. For old=000 use the first clause, else the "
    "second. A clause Aij means column i AND j, Oij OR, Xij XOR. Columns 1 2 3 "
    "are bits. Repeating a column under A or O copies it. Each pair must yield "
    "different bits. Preserve earlier fixes. Return two clauses together."
)


def seeds():
    return prior.replay(SOURCE)[0]["opening"]


def panel_hash():
    return digest([prior.panel_hash(), hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                   seeds(), lab.PAIRS, ARMS, ROUNDS, TASK])


def job(n, seat, arm, turn, code, memory):
    missed = lab.failures(n, code)
    layout = lab.LAYOUTS[n]
    counts = [sum(lab.BRANCHES[i] == branch for i in missed) for branch in (0, 1)]
    lines = [TASK, layout.domain + " proposal " + code,
             f"Misses: old=000 {counts[0]}/4, other {counts[1]}/3."]
    if arm != "counts":
        lines += ["Required pairs (old: inputs vs inputs)"] + [lab.describe(n, i) for i in memory]
    lines.append("Repaired formula:")
    messages = [dict(role="system", content=f"You are {seat}, a measurement designer."),
                dict(role="user", content="\n".join(lines))]
    clauses = lab.options(n, memory if arm == "guarded" else ())
    grammar = "root ::= quiet linked\n"
    for name, options in zip(("quiet", "linked"), clauses):
        start = (SEATS.index(seat) + n) % len(options)
        ordered = options[start:] + options[:start]
        grammar += name + " ::= " + " | ".join(map(json.dumps, ordered)) + "\n"
    meta = dict(id=f"{turn}/{arm}/{n}/{seat}", model=ASSIGN[seat], input=digest([messages, grammar]))
    return meta, messages, grammar


def run(ask):
    initial = seeds()
    books = {a: [{s: [] for s in SEATS} for _ in lab.LAYOUTS] for a in ARMS}
    for model in MODELS_ONCE:
        for seat in SEATS:
            if ASSIGN[seat] != model:
                continue
            for n, start in enumerate(initial):
                for arm in ARMS:
                    code, memory = start[seat], ()
                    for turn in range(1, ROUNDS+1):
                        if not lab.failures(n, code):
                            break
                        if arm != "counts":
                            memory = lab.add(memory, lab.witness(n, code, memory))
                        answer = ask(*job(n, seat, arm, turn, code, memory))
                        if answer not in lab.language.VALID:
                            raise ValueError("Invalid program")
                        if arm == "guarded" and set(memory).intersection(lab.failures(n, answer)):
                            raise ValueError("Guard violation")
                        books[arm][n][seat].append((memory, answer))
                        code = answer
    return books


def replay(path=HERE / "calls.jsonl"):
    rows = list(map(json.loads, Path(path).read_text().splitlines()))
    it = iter(rows)
    try:
        books = run(lambda meta, messages, grammar: prior.validate(next(it), meta))
    except StopIteration as e:
        raise ValueError("Missing repair") from e
    if next(it, None) is not None or len(rows) > LIMIT:
        raise ValueError("Unexpected repair")
    return books, dict(calls=len(rows), **{k: sum(row[k] for row in rows)
                                         for k in ("ms", "in_tokens", "out_tokens")})

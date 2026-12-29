"""Direct policy proposals. No judge, outcome, answer key or score on the board."""
import json
from pathlib import Path

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import panel

HERE = Path(__file__).resolve().parent
STAGES = ("opening", "private", "shared")
CALLS = len(panel.PANEL)*len(SEATS)*len(STAGES)
INSTRUCTIONS = (
    "Four seats voted yes and two no. Each row is an equally likely world. "
    "Y means at least three controllers among the four yes seats, X means fewer. "
    "Each paid check A B C returns its column bit (1 shared control, 0 separate). "
    "The actual row is hidden. If identical rows of bits have opposite labels, "
    "those worlds are undecidable. Classify F if all worlds decidable, P if only "
    "some, N if none. Minimize mean cost to decide every possible case. "
    "Return N alone to abstain everywhere for free. Otherwise give F or P then "
    "three letters: first check, next if 0, next if 1. Do not repeat the first. "
    "Last unused check automatic if needed. Stop automatically when labels agree "
    "or remaining rows have identical bits."
)


def panel_hash():
    return digest([panel.manifest(), panel.PLANS, STAGES, SEATS, ASSIGN, INSTRUCTIONS])


def job(m, role, stage, opening):
    n = panel.PANEL.index(m)
    start = (SEATS.index(role) + n) % len(panel.PLANS)
    choices = panel.PLANS[start:] + panel.PLANS[:start]
    lines = [INSTRUCTIONS, m.domain, "A B C", "Prices " + " ".join(map(str, m.prices))]
    lines += [f"{bits} {label}" for bits, label in zip(m.signals, m.labels)]
    if stage != "opening":
        lines.append("Your proposal " + opening[role])
        if stage == "shared":
            lines += [s + " " + opening[s] for s in SEATS if s != role]
        lines.append("Recheck the evidence and prices. Keep or revise your plan.")
    messages = [dict(role="system", content=f"You are {role}, an evidence planner."),
                dict(role="user", content="\n".join(lines + ["Plan:"]))]
    grammar = "root ::= " + " | ".join(json.dumps(a) for a in choices) + "\n"
    meta = dict(id=f"{stage}/{n}/{role}", model=ASSIGN[role], input=digest([messages, grammar]))
    return meta, messages, grammar


def run(ask):
    books = {a: [{} for _ in panel.PANEL] for a in STAGES}
    for stage in STAGES:
        for model in MODELS_ONCE:
            for role in SEATS:
                if ASSIGN[role] != model:
                    continue
                for n, m in enumerate(panel.PANEL):
                    answer = ask(*job(m, role, stage, books["opening"][n]))
                    if answer not in panel.PLANS:
                        raise ValueError("Invalid plan")
                    books[stage][n][role] = answer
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

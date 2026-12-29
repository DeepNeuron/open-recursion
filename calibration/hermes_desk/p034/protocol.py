"""One opening and three isolated revision conditions. Only practice is visible."""
import json
from pathlib import Path

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab, panel

HERE = Path(__file__).resolve().parent
STAGES = ("opening", "private", "peers", "shared")
CALLS = len(panel.LAYOUTS)*len(SEATS)*len(STAGES)
TASK = (
    "Design a one-bit disclosure about four supporters. Y means at least three "
    "controllers. X means fewer. Equal old records with opposite labels must get "
    "different bits. Use only the three new signals shown in columns 1,2,3. "
    "Write two clauses together. Use the first if old=000, second otherwise. "
    "Each clause has a gate (A AND, O OR, X XOR) then two column digits. "
    "Repeating a digit with AND or OR copies that column. Output six characters."
)


def panel_hash():
    return digest([panel.manifest(), lab.PROGRAMS, STAGES, SEATS, ASSIGN, TASK])


def job(layout, role, stage, opening):
    n = panel.LAYOUTS.index(layout)
    start = (SEATS.index(role) + n) % len(lab.CLAUSES)
    clauses = lab.CLAUSES[start:] + lab.CLAUSES[:start]
    lines = [TASK, layout.domain, "old | 123 | label"]
    lines += [f"{panel.legacy(w)} | {panel.bits(w, layout.links)} | {panel.label(w)}"
              for w in panel.PRACTICE]
    if stage != "opening":
        peers = [s for s in SEATS if s != role] if stage != "private" else []
        lines.append("Opening clauses" + ("" if stage == "peers" else
                     " and missed pairs (old=000, otherwise). Aim for zero in both."))
        for s in [role, *peers]:
            code = opening[s]
            detail = "" if stage == "peers" else " " + str(lab.feedback(layout, code))
            lines.append(s + " " + code + detail)
        lines.append("Keep, recombine or revise.")
    messages = [dict(role="system", content=f"You are {role}, a measurement designer."),
                dict(role="user", content="\n".join(lines + ["Two clauses:"]))]
    grammar = "root ::= gate gate\ngate ::= " + " | ".join(map(json.dumps, clauses)) + "\n"
    meta = dict(id=f"{stage}/{n}/{role}", model=ASSIGN[role], input=digest([messages, grammar]))
    return meta, messages, grammar


def run(ask):
    books = {a: [{} for _ in panel.LAYOUTS] for a in STAGES}
    for stage in STAGES:
        for model in MODELS_ONCE:
            for role in SEATS:
                if ASSIGN[role] != model:
                    continue
                for n, m in enumerate(panel.LAYOUTS):
                    answer = ask(*job(m, role, stage, books["opening"][n]))
                    if answer not in lab.VALID:
                        raise ValueError("Invalid observable")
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

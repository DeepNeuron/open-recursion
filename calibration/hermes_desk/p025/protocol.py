"""Generate calibration-only prompts. Share a frozen blackboard between rounds."""
import json
from pathlib import Path

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab

HERE = Path(__file__).resolve().parent
ARMS = ("private", "shared")
ROUNDS = 4
SPECIALTY = dict(zip(SEATS, "RXPMSX", strict=True))
DESCRIPTIONS = {
    "R": "R followed by one letter reads that pin.",
    "X": "X followed by two increasing letters returns 1 when those pins differ.",
    "P": "P followed by three increasing letters returns 1 for an odd number of ones.",
    "M": "M followed by three increasing letters returns 1 for two or more ones.",
    "S": "S followed by three distinct letters reads the second if the first is 1, else the third.",
}
CALLS = len(lab.FAMILIES) * len(SEATS) * (1 + (ROUNDS - 1) * len(ARMS))


def panel_hash():
    return digest([lab.BANKS, lab.FORMS, SPECIALTY, ROUNDS, ASSIGN,
                   [[lab.panel(c, p) for p in lab.PHASES] for c in lab.FAMILIES]])


def options(role, history):
    tried = {e for s, e in history if s == role}
    return [e for e in lab.FORMS if e[0] == SPECIALTY[role] and e not in tried]


def job(case, role, arm, round_no, rows, history):
    visible = [(s, e) for s, e in history if arm == "shared" or s == role]
    board = "\n".join(f"{s} {e} {lab.profile(e, rows)[1]}" for s, e in visible)
    table = "\n".join(m + ": " + " ".join(x for x, y in rows if y == m) for m in lab.MODES)
    system = f"You are {role}, a sensor scientist. Return one new formula only."
    user = (
        "Each six-bit reading is in pin order ABCDEF. Invent a binary coordinate. "
        "It must be constant across all four readings of each mode, with two modes "
        "at 0 and two at 1. Together two different partitions identify all four modes. "
        "Prefer a split that has not yet been found, even after swapping 0 and 1. "
        + DESCRIPTIONS[SPECIALTY[role]] + "\n" + table +
        "\nPrior trials and checks:\n" + (board or "None") + "\nFormula:")
    messages = [dict(role="system", content=system), dict(role="user", content=user)]
    choices = options(role, visible)
    grammar = "root ::= " + " | ".join(f'"{e}"' for e in choices) + "\n"
    meta = dict(id=f"{case}/{round_no}/{arm}/{role}", model=ASSIGN[role],
                input=digest([messages, grammar]))
    return meta, messages, grammar, choices


def run(ask):
    books = {c: {a: [] for a in ARMS} for c in lab.FAMILIES}
    for n in range(1, ROUNDS + 1):
        pending = {}
        for model in MODELS_ONCE:
            for role in SEATS:
                if ASSIGN[role] != model:
                    continue
                for case in lab.FAMILIES:
                    for arm in (("initial",) if n == 1 else ARMS):
                        prior = () if n == 1 else tuple(books[case][arm])
                        meta, messages, grammar, choices = job(
                            case, role, arm, n, lab.panel(case, 0), prior)
                        answer = ask(meta, messages, grammar)
                        if answer not in choices:
                            raise ValueError("Illegal formula")
                        for dest in (ARMS if n == 1 else (arm,)):
                            pending[case, dest, role] = answer
        # Server scheduling never breaks ties or exposes same-round proposals.
        for case in books:
            for arm in ARMS:
                books[case][arm].extend((s, pending[case, arm, s]) for s in SEATS)
    return books


def replay(path=HERE / "calls.jsonl"):
    records = iter(map(json.loads, Path(path).read_text().splitlines()))
    usage = dict(calls=0, ms=0, in_tokens=0, out_tokens=0)

    def read(expected, messages, grammar):
        row = next(records, None)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("Unbound proposal")
        for key in ("ms", "in_tokens", "out_tokens"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError("Bad usage")
            usage[key] += row[key]
        usage["calls"] += 1
        return row["answer"]

    books = run(read)
    if usage["calls"] != CALLS or list(records):
        raise ValueError("Wrong record count")
    return books, usage

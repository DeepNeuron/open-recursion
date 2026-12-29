"""PARALLAX-020. Commit every proposed state before exposing any intervention."""
import hashlib
import json
import re
from pathlib import Path

from ..benchmark import MODELS, SEATS
from . import laws as lab

HERE = Path(__file__).resolve().parent
ARMS = ("raw", "gap")
RULE = r'''root ::= "KEEP" | "UNKNOWN" | "STATE " expr
expr ::= leaf | "(" part op part ")"
part ::= leaf | "(" leaf op leaf ")"
leaf ::= [ABC0]
op ::= "+" | "-" | "*"
'''
FORECAST = r'''root ::= num "," num "," num "," num "," num "," num
num ::= "0" | "-"? [1-9]
'''


def digest(x):
    return hashlib.sha256(json.dumps(x, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def panel_hash():
    return digest(dict(grid=lab.GRID, train=lab.TRAIN, holdout=lab.TEST, direct=lab.DIRECT,
                       observations={w: lab.observations(w, "native") for w in lab.WORLDS},
                       laws={w: [lab.hidden(w, *p) for p in lab.GRID] for w in lab.DETERMINATE}))


def job(stage, arm, world, panel, seat, proposal=None):
    """The transport ID and world are never sent to the model."""
    system = f"You are the {seat} analyst in a simulated physics lab. Return only the requested answer."
    if stage == "law":
        gap = arm == "gap"
        header = "X A B C Y" + (" gap" if gap else "")
        rows = [" ".join(map(str, r if gap else r[:-1])) for r in lab.observations(world, panel)]
        intro = ("A sample receives drive X after preparations A, B, C. Its measured response is Y. "
                 "Each input is -1, 0 or 1. The old model is Y=X. "
                 "If a missing state S is needed, define it from the preparations so Y=X+S. "
                 "Use only A, B, C, 0 and binary +, -, * with parentheses around every operation. "
                 "At most two nested operations on any path. "
                 "Answer KEEP if Y=X is uniquely sufficient, STATE followed by your formula if "
                 "one function fits, or UNKNOWN if no function fits or different functions fit. "
                 "Equivalent formulas count as one function.")
        if gap:
            intro += " The last column is the instrument's computed gap Y-X."
        user = "\n".join([intro, header, *rows, "Answer:"])
        grammar = RULE
    elif stage == "forecast" and proposal is not None:
        # No adaptation using model feedback. The rule is now immutable.
        rows = [" ".join(map(str, r)) for r in lab.inputs(panel)]
        user = "\n".join(["Predict Y for six new runs. Apply your committed rule exactly.",
                          f"Rule: {proposal}. KEEP means Y=X. STATE gives S in Y=X+S.",
                          "If you chose UNKNOWN, give your best numerical guesses. "
                          "Return six signed integers separated by commas in row order.",
                          "X A B C", *rows, "Predictions:"])
        grammar = FORECAST
    else:
        raise ValueError("Incomplete stage")
    messages = [dict(role="system", content=system), dict(role="user", content=user)]
    return dict(id="/".join((stage, arm, world, panel, seat)), seat=seat,
                model=MODELS[SEATS.index(seat)], input=digest([messages, grammar])), messages, grammar


def expression(proposal):
    if proposal == "UNKNOWN":
        return None
    if proposal == "KEEP":
        return "0"
    if not proposal.startswith("STATE "):
        raise ValueError("Invalid proposal")
    expr = proposal[6:]
    lab.parse(expr)
    return expr


def run(ask):
    proposals = {}
    for arm in ARMS:
        for world in lab.WORLDS:
            for panel in lab.PANELS:
                for seat in SEATS:
                    key = arm, world, panel, seat
                    proposal = ask(*job("law", *key))
                    expression(proposal)
                    proposals[key] = proposal
    direct = {}
    for key, proposal in proposals.items():
        if key[1] in lab.DETERMINATE:
            answer = ask(*job("forecast", *key, proposal))
            if not re.fullmatch(r"(?:0|-?[1-9])(?:,(?:0|-?[1-9])){5}", answer):
                raise ValueError("Invalid forecast")
            direct[key] = tuple(map(int, answer.split(",")))
    return proposals, direct


def replay(path=HERE / "calls.jsonl"):
    rows = iter(json.loads(line) for line in Path(path).read_text().splitlines())
    usage = dict(calls=0, ms=0, in_tokens=0, out_tokens=0)

    def read(expected, messages, grammar):
        row = next(rows, None)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("Missing or mismatched response")
        for k in ("ms", "in_tokens", "out_tokens"):
            if type(row[k]) is not int or row[k] < 0:
                raise ValueError("Invalid measurement")
            usage[k] += row[k]
        usage["calls"] += 1
        return row["answer"]

    results = run(read)
    sentinel = object()
    if next(rows, sentinel) is not sentinel or usage["calls"] != 384:
        raise ValueError("Unexpected matrix size")
    return results, usage

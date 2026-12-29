"""The library stores certified data only. No prompt edits or weight updates."""
import json
from pathlib import Path

from ..benchmark import MODELS, SEATS
from ..p021.protocol import digest
from . import lab

HERE = Path(__file__).resolve().parent
ARMS = ("bare", "literal", "private", "shared")
ASSIGN = dict(zip(SEATS, MODELS, strict=True))
MODELS_ONCE = tuple(dict.fromkeys(MODELS))


def panel_hash():
    return digest([lab.CASES, lab.ORDERS, lab.old.RACKS, lab.old.WORDS, ARMS, ASSIGN,
                   {k: [lab.gate(k, t) for t in lab.BITS] for k in "PMS"},
                   {r: lab.old.apparatus(lab.old.RACKS[r][0]) for r in lab.old.CONTROLS}])


def archive(history, seat, arm):
    """Pool only calibration successes. Retain first occurrence for deterministic reuse."""
    if arm not in ARMS:
        raise ValueError("Bad condition")
    records = {}
    for role, case, expr in history:
        if case not in lab.ROUND1 | lab.ROUND2:
            raise ValueError("Transfer feedback forbidden")
        if arm == "bare" or (arm == "private" and role != seat):
            continue
        signature = lab.abstract(case, "native", expr)
        if lab.invariant(signature):
            key = expr if arm == "literal" else signature
            records.setdefault(key, []).append([role, case, expr])
    return records


def compile_rule(case, order, library):
    """First matching typed pattern. This decoder never queries a detector."""
    for rule in library:
        for expr in lab.designs(case):
            if lab.abstract(case, order, expr) == rule:
                return expr
    return None


def job(case, order, role, arm, history):
    calibration = case in lab.ROUND1 | lab.ROUND2
    book = archive(history, role, arm)
    memory = "No examples."
    if book:
        label = ("gate and old pin numbers, wiring may differ" if arm == "literal"
                 else "gate and required flip bits of its three ordered inputs, not pin numbers")
        memory = f"Successful examples ({label}): " + " ".join(book)
    options = list(lab.designs(case))
    if not calibration:
        options.append("NONE")
    system = f"You are the {role} instrument designer. Return one circuit code only."
    user = (
        "Old measurements cannot distinguish eight pairs of theories. Build ONE new bit. "
        "Pin numbers 0,1,2,3 each carry a binary signal. Between partners, a flip of 1 "
        "toggles that pin and 0 leaves it unchanged. Your output must toggle for EVERY "
        "possible input. Wire three distinct pins x,y,z in order to one gate. "
        "P is XOR of all three. M is majority. S returns y when x=1, else z. "
        f"Available gates: {lab.CASES[case][2]}. Flip bits at pins 0,1,2,3: {lab.flips(case, order)}. "
        f"{memory} Output gate then three different pin numbers."
        + ("" if calibration else " If impossible output NONE."))
    messages = [dict(role="system", content=system), dict(role="user", content=user)]
    grammar = "root ::= " + " | ".join(f'"{x}"' for x in options) + "\n"
    meta = dict(id="/".join([case, order, role, arm]), model=ASSIGN[role],
                input=digest([messages, grammar]))
    return meta, messages, grammar, options


def run(ask):
    history, tests = [], {}
    for phase, cases in enumerate((lab.ROUND1, lab.ROUND2, lab.TRANSFER | lab.SEALED)):
        frozen = tuple(history)
        for model in MODELS_ONCE:
            for role in SEATS:
                if ASSIGN[role] != model:
                    continue
                for case in cases:
                    if phase < 2:
                        conditions = [("native", "private")]
                    else:
                        conditions = [(order, arm) for order in lab.ORDERS for arm in ARMS]
                    for order, arm in conditions:
                        meta, messages, grammar, options = job(case, order, role, arm, frozen)
                        answer = ask(meta, messages, grammar)
                        if answer not in options:
                            raise ValueError("Illegal response")
                        if phase < 2:
                            history.append((role, case, answer))
                        else:
                            tests[role, case, order, arm] = answer
    return history, tests


def replay(path=HERE / "calls.jsonl"):
    rows = iter(map(json.loads, Path(path).read_text().splitlines()))
    usage = dict(calls=0, ms=0, in_tokens=0, out_tokens=0)

    def read(expected, messages, grammar):
        row = next(rows, None)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("Missing or unbound record")
        for key in ("ms", "in_tokens", "out_tokens"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError("Invalid usage")
            usage[key] += row[key]
        usage["calls"] += 1
        return row["answer"]

    history, tests = run(read)
    end = object()
    if usage["calls"] != 468 or next(rows, end) is not end:
        raise ValueError("Unexpected record count")
    return history, tests, usage

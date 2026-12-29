"""Freeze a four-reading battery, then fork each history for two separate reviews."""
import json
from pathlib import Path

from ..benchmark import MODELS, SEATS
from ..p021.protocol import digest
from . import lab

HERE = Path(__file__).resolve().parent
ARMS = ("review", "witness")


def panel_hash():
    return digest(dict(racks=lab.RACKS, presentations=lab.PERM, designs=lab.DESIGNS,
                       instruments={r: lab.apparatus(r) for r, _ in lab.RACKS.values()},
                       old={r: lab.old.measurements(r) for r, _ in lab.RACKS.values()}))


def job(rack, order, seat, stage="draft", draft=None):
    rig, _ = lab.RACKS[rack]
    left, reduced, _ = lab.apparatus(rig)
    choices = " ".join(f"{k}={v}" for k, v in lab.menu(rack, order).items())
    system = f"You are the {seat} experimentalist in a simulated laboratory. Output only the requested code."
    question = (
        f"All 16 candidate four-bit R sensor maps match all 8 previous tests starting at L (map {left}). "
        f"Start at R instead. The return edge maps bits 0,1 to {reduced[0]},{reduced[1]}. "
        "Choose four settings so every pair of R maps gives different four-bit results. "
        "A setting lists R states to prepare. It reports the XOR (parity) of their returned bits. "
        "For example 02 combines states 0 and 2. A difference is invisible if every chosen "
        "setting includes an even number of its changed states.\n"
        f"{choices}\nPropose four distinct letters in alphabetical order, even if unsure.")
    messages = [dict(role="system", content=system), dict(role="user", content=question)]
    options = list(lab.DESIGNS)
    if stage in ARMS:
        selected = lab.probes(rack, order, draft)
        feedback = "Recheck all settings and your design."
        if stage == "witness":
            blind = lab.misses(selected)
            feedback = ("Your tests cannot see flips at states " +
                        ",".join(str(i) for i, bit in enumerate(blind[0]) if bit == "1") + "."
                        if blind else "Your four settings distinguish all maps.")
        messages.extend([dict(role="assistant", content=draft), dict(role="user", content=(
            feedback + " Return a complete four-letter design in alphabetical order. "
            "If no four settings can distinguish all maps, return BLIND."))])
        options.append("BLIND")
    elif stage != "draft" or draft is not None:
        raise ValueError("Bad stage")
    grammar = "root ::= " + " | ".join(f'"{s}"' for s in options) + "\n"
    meta = dict(id="/".join((rack, order, seat, stage)), seat=seat,
                model=MODELS[SEATS.index(seat)], input=digest([messages, grammar]))
    return meta, messages, grammar


def run(ask):
    answers = {}
    for rack in lab.RACKS:
        for order in lab.ORDERS:
            for seat in SEATS:
                key = rack, order, seat
                draft = ask(*job(*key))
                lab.probes(rack, order, draft)
                record = dict(draft=draft)
                for arm in ARMS:
                    answer = ask(*job(*key, arm, draft))
                    if answer != "BLIND":
                        lab.probes(rack, order, answer)
                    record[arm] = answer
                answers[key] = record
    return answers

def replay(path=HERE / "calls.jsonl"):
    records = iter(json.loads(line) for line in Path(path).read_text().splitlines())
    usage = dict(calls=0, ms=0, in_tokens=0, out_tokens=0)

    def read(expected, messages, grammar):
        row = next(records, None)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("Missing or mismatched response")
        for k in ("ms", "in_tokens", "out_tokens"):
            if type(row.get(k)) is not int or row[k] < 0:
                raise ValueError("Invalid usage")
            usage[k] += row[k]
        usage["calls"] += 1
        return row["answer"]

    answers = run(read)
    end = object()
    if next(records, end) is not end or usage["calls"] != 324:
        raise ValueError("Unexpected records")
    return answers, usage

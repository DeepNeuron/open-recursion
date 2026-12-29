"""Commit a candidate, then fork the exact same search history into two revisions."""
import json
from pathlib import Path

from ..benchmark import MODELS, SEATS
from ..p021.protocol import digest
from . import structures as lab

HERE = Path(__file__).resolve().parent
ARMS = ("review", "witness")


def panel_hash():
    return digest(dict(specs=[[lab.instrument(c, o) for o in lab.ORDERS] for c in lab.CASES],
                       labels=lab.LABELS, preparations=lab.PREPARATIONS, paths=lab.PATHS,
                       readings={c: [lab.measurements(c), lab.fault(c)] for c in lab.UNIQUE}))


def task(spec):
    if "rows" in spec:
        anchors = ", ".join(f"h({i})={y}" for i, y in spec["anchors"])
        return ("Find an onto monoid homomorphism from four preparations to two detector bits. "
                "Each string lists outputs at inputs 0,1,2,3. "
                f"Rows of combine(i,j) for i=0,1,2,3: {' '.join(spec['rows'])}. "
                f"h({spec['unit']})=0. Calibration: {anchors}. "
                f"h(combine(i,j)) must equal h(i) {spec['target'].upper()} h(j) for every pair. "
                "Use both bits. Write four bits h(0)h(1)h(2)h(3) without spaces.")
    rows = "; ".join(f"{e}: {fine} -> {coarse}" for e, fine, coarse in spec["edges"])
    return ("Find a natural transformation between two diagrams of instruments L,R. "
            "Each fine instrument has states 0,1,2,3 and each reduced one has bits 0,1. "
            "f and g go from L to R, r goes from R to L. Tables list outputs in input order. "
            f"Fine -> reduced tables: {rows}. "
            "For every edge and fine input, moving then reading the destination bit must equal "
            "reading the source bit then moving on the reduced edge. "
            f"L({spec['anchor']})=0. Each map uses both bits. "
            "Write eight bits L(0)L(1)L(2)L(3)R(0)R(1)R(2)R(3) without spaces.")


def job(case, order, seat, stage="draft", draft=None):
    spec = lab.instrument(case, order)
    length = 4 if "rows" in spec else 8
    grammar = "root ::= " + " ".join(["[01]"] * length)
    system = f"You are the {seat} analyst in a synthetic lab. Return only the requested code."
    user = task(spec) + " Propose one candidate even if unsure."
    messages = [dict(role="system", content=system), dict(role="user", content=user)]
    if stage in ARMS:
        problem = lab.witness(spec, draft)
        feedback = "Review the candidate using the original tables."
        if stage == "witness":
            feedback = problem or "All map constraints passed. Uniqueness has not been checked."
        messages.extend([dict(role="assistant", content=draft), dict(role="user", content=(
            feedback + " Return the corrected bit string if exactly one map fits. "
            "If none fits, return NONE. If more than one fits, return MANY."))])
        grammar += ' | "NONE" | "MANY"'
    elif stage != "draft" or draft is not None:
        raise ValueError("Unknown stage")
    grammar += "\n"
    return dict(id="/".join((case, order, seat, stage)), seat=seat,
                model=MODELS[SEATS.index(seat)], input=digest([messages, grammar])), messages, grammar


def run(ask):
    result = {}
    for c in lab.CASES:
        for order in lab.ORDERS:
            spec = lab.instrument(c, order)
            for seat in SEATS:
                key = c, order, seat
                draft = ask(*job(*key))
                lab.witness(spec, draft)
                answers = dict(draft=draft)
                for arm in ARMS:
                    answer = ask(*job(*key, arm, draft))
                    if answer not in ("NONE", "MANY"):
                        lab.witness(spec, answer)
                    answers[arm] = answer
                result[key] = answers
    return result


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
    if next(records, end) is not end or usage["calls"] != 360:
        raise ValueError("Unexpected records")
    return answers, usage

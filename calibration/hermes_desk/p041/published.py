"""Recheck only the fixed, public margins. No inference or case records needed."""
from pathlib import Path
import json

from .score import METRICS
from .protocol import ARMS, TOTAL

HERE = Path(__file__).resolve().parent
COUNTS = ("cases", "calls", "requests", "initial_correct", "requests_on_error",
          "requests_ask_first", "requested_both_correct")


def numbers(d, keys):
    if type(d) is not dict or set(d) != set(keys):
        raise ValueError("Unexpected release fields")
    if not all(type(d[k]) is int and d[k] >= 0 for k in keys):
        raise ValueError("Counts must be natural numbers")
    return [d[k] for k in keys]


def validate(report):
    if not isinstance(report, dict) or set(report) != {*COUNTS, "policies"}:
        raise ValueError("Unexpected release fields")
    top = numbers({k: report[k] for k in COUNTS}, COUNTS)
    n, calls, q, initial, on_error, first, both = top
    if (n != TOTAL or calls != 4*n + 4*q or q > n or initial > n
            or on_error > min(q,n-initial) or q-on_error > initial
            or first > min(q,n//2) or q-first > n//2 or both > q):
        raise ValueError("Request accounting")
    policies = report["policies"]
    if type(policies) is not dict or set(policies) != set(ARMS):
        raise ValueError("Unexpected policies")
    rows = [numbers(policies[a], METRICS) for a in ARMS]
    retry = rows[0][1]
    if rows[0][6:8] != [0,0]:
        raise ValueError("Unpaired comparator")
    for edit,last,unique,amb,inc,lost,gain,harm,foil,new,copies in rows:
        if (unique > 108 or amb > 18 or inc > 18 or unique+amb+inc != last
                or edit > n or lost > edit or edit-lost > last or last+lost > n
                or gain+harm > q or last+harm != retry+gain or harm > retry or gain > n-retry
                or new > foil or foil > q or foil+edit > n or copies > n):
            raise ValueError("Inconsistent policy totals")
    if both > min(rows[1][1], rows[2][1]):
        raise ValueError("Impossible joint count")
    return top, rows


def emit():
    top, rows = validate(json.loads((HERE / "pooled.json").read_text()))
    print("import Std\nnamespace Published")
    print("def totals : List Nat :=", top)
    print("def arms : List (List Nat) :=", rows)
    print("end Published")


if __name__ == "__main__":
    emit()

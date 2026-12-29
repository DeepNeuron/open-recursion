"""Only numerical margins enter the public verifier."""
from pathlib import Path
import json

from .protocol import ARMS, ACTIONS, N
from .score import BASE_CALLS, FIELDS

HERE = Path(__file__).resolve().parent


def numbers(obj, names):
    if type(obj) is not dict or set(obj) != set(names) or any(type(x) is not int for x in obj.values()):
        raise ValueError("Unexpected aggregate fields")
    return [obj[k] for k in names]


def validate(report):
    labels = ("cases", "calls", "oracle")
    if type(report) is not dict or set(report) != {*labels, "fixed", "policies"}:
        raise ValueError("Unexpected report")
    n,calls,oracle = numbers({k:report[k] for k in labels},labels)
    fixed = numbers(report["fixed"],ACTIONS)
    # Each correct provisional bit on the 36 visible contexts adds 16 to
    # SELF vs a wrong bit and 1 to the oracle vs a second look costing 1.
    known_correct = oracle-576
    if (n != N or calls not in range(BASE_CALLS,BASE_CALLS+6*n+1)
            or not 0 <= known_correct <= 36
            or fixed != [16*known_correct-576,252,144,144,0]):
        raise ValueError("Panel or comparator accounting")
    policies = report["policies"]
    if type(policies) is not dict or set(policies) != set(ARMS):
        raise ValueError("Unknown condition")
    rows = []
    for arm in ARMS:
        row = numbers(policies[arm],FIELDS)
        route,real,fee,opt,own,ask,left,right,wait,ok,bad,defer,waste,switch = row
        paid = ask+left+right
        if (min(row[2:]) < 0 or own+paid+wait != n or opt > n
                or not paid <= fee <= 3*paid or (fee-paid)%2 or waste > paid
                or ok+bad+defer != 2*n or defer < 2*wait or defer > 2*(wait+paid)
                or -10*n-fee > real or real != 3*ok-5*bad-fee or not real <= route <= oracle
                or switch > min(18,ask,left+right) or (arm == "noask" and ask)):
            raise ValueError("Invalid policy margins")
        rows.append(row)
    if calls-BASE_CALLS > 2*sum(sum(row[5:8]) for row in rows):
        raise ValueError("Excess follow-ups")
    return [n,calls,oracle,*fixed],rows


def emit():
    totals,rows = validate(json.loads((HERE/"pooled.json").read_text()))
    print("import Std\nnamespace Published")
    print("def totals : List Int :=",totals)
    print("def rows : List (List Int) :=",rows)
    print("end Published")


if __name__ == "__main__":
    emit()

"""Validate public release shape, paired margins and generate proof inputs."""
import json
from . import protocol as p, score


def require(ok):
    if not ok:
        raise ValueError("Unexpected disclosure or invalid pooled count")


def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names))


def validate(data):
    fields(data, ("cases", "calls", "tokens", "arms", "reference"))
    n, calls, tokens = (data[k] for k in ("cases", "calls", "tokens"))
    require(all(type(v) is int for v in (n, calls, tokens)))
    require(n == 216 and 792 <= calls <= 1224 and calls <= tokens <= 2048*calls)
    ref, arms = data["reference"], data["arms"]
    fields(ref, p.KINDS)
    fields(arms, p.ARMS)
    oracle = [ref[k] for k in p.KINDS]
    require(all(type(v) is int and 0 <= v <= 36 for v in oracle) and oracle[4:] == [0, 0])
    rows = []
    for arm in p.ARMS:
        fields(arms[arm], p.KINDS)
        for kind in p.KINDS:
            cell = arms[arm][kind]
            fields(cell, score.FIELDS)
            row = [cell[k] for k in score.FIELDS]
            require(all(type(v) is int and 0 <= v <= 36 for v in row))
            family, hits, both, executed, gained, lost, expanded = row
            raw = arms["rows"][kind]["exact"]
            require(2*both <= hits <= min(18+both, family))
            require(hits+lost == raw+gained and gained <= hits and raw+gained <= 36)
            require(executed <= min(ref[kind], hits) and hits+ref[kind] <= 36+executed)
            if kind == "expand":
                require(family == expanded)
            else:
                require(family+expanded <= 36)
            if kind not in ("restructure", "expand"):
                require(family == hits)
            if arm == "rows":
                require(gained == lost == 0)
            rows.append(row)
    return rows, oracle


def public_case(c):
    # Train inputs, labels, test inputs, incumbent and reference indices only.
    return "".join(map(p.bits, c.inputs)) + c.observed + "".join(map(p.bits, c.probes)) + (
        str(p.RULES.index(c.incumbent)) + str(p.CHOICES.index(p.target(c))))


if __name__ == "__main__":
    report = json.loads((score.HERE/"pooled.json").read_text())
    matrix, reference = validate(report)
    print("namespace Public")
    print("def panel : String :=", json.dumps(" ".join(map(public_case, p.cases()))))
    print("def cells : List (List Nat) :=", matrix)
    print("def refHits : List Nat :=", reference)
    print("def calls : Nat :=", report["calls"])
    print("def tokens : Nat :=", report["tokens"])
    print("end Public")

"""Validate fixed public margins and generate aggregate Lean inputs."""
import json

from . import protocol as p, score


def require(ok):
    if not ok:
        raise ValueError("Inconsistent or unexpected pooled data")


def keys(record, fields):
    require(type(record) is dict and set(record) == set(fields))


def numbers(values):
    require(all(type(x) is int and x >= 0 for x in values))


def validate(report):
    keys(report, ("cases", "calls", "tokens", "repairs", "evidence"))
    n, calls, tokens = (report[k] for k in ("cases", "calls", "tokens"))
    numbers([n, calls, tokens])
    require(n == 72 and 18*n <= calls <= 44*n and calls <= tokens <= 2048*calls)
    repairs, evidence = report["repairs"], report["evidence"]
    keys(repairs, p.ARMS)
    keys(evidence, ("2", "4"))
    paths, curves = [], []
    for name, supplied in p.ARMS.items():
        r = repairs[name]
        keys(r, score.REPAIR)
        row = [r[k] for k in score.REPAIR]
        numbers(row)
        wins, gained, lost, clean, suffix, wait, checks, steps, used, fees = row
        base = repairs["natural"]["correct"]
        require(wins <= 54 and wait <= 18 and gained <= wins and lost <= base)
        require(wins + lost == base + gained and gained + base <= 54)
        require(clean <= min(gained, suffix) and suffix <= wins and suffix-clean <= base-lost)
        require(checks == 54*len(supplied) and steps <= used <= min(tokens, 2048*steps))
        # Every non-WAIT makes two additional calls or receives those steps.
        extra = steps + checks - 4*54
        require(0 <= extra <= 108 and extra % 2 == 0)
        purchases = extra//2
        require(wins <= purchases <= fees <= 3*purchases and (fees-purchases) % 2 == 0)
        if not supplied:
            require(gained == lost == clean == 0)
        if 3 in supplied:
            required = sum(c.fees[p.panel.ROUTES.index(p.panel.targets(c)[3])]
                           for c in p.panel.cases() if p.panel.targets(c)[3] != "WAIT")
            require(purchases == 54 and wait == 18 and fees == required)
        if 4 in supplied:
            require(suffix == wins and clean == gained)
        paths.append(row)

    for mass in p.MASSES:
        group = evidence[str(mass)]
        keys(group, p.FORMS)
        for form in p.FORMS:
            v = group[form]
            keys(v, score.EVIDENCE)
            row = [v[k] for k in score.EVIDENCE]
            numbers(row)
            size, a, b, c, d, errors, reversals, aligned, up, down, rare, *bins = row
            require(size <= 36 and max(a,b,c,d,rare,reversals,aligned) <= size)
            require(reversals + aligned <= size and up <= min(d,size-a) and down <= a)
            require(a+up == d+down and down <= reversals)
            require(errors == a+b+(size-c if mass == 2 else c)+size-d)
            require(size-aligned <= errors <= 4*(size-aligned))
            require(sum(bins) == size and bins[4] == size-d and sum(bins[:3]) <= c)
            require(bins[0] <= min(a-down,b,c))
            require(bins[0]+bins[1] <= b and bins[3] <= size-c)
            require(aligned <= bins[2 if mass == 2 else 3])
            require((size, rare) == (group["passive"]["eligible"], group["passive"]["rare"]))
            curves.append(row)
    return paths, curves


def emit():
    report = json.loads((score.HERE/"pooled.json").read_text())
    paths, curves = validate(report)
    print("import Std\nnamespace Published")
    print("def paths : List (List Nat) :=", paths)
    print("def curves : List (List Nat) :=", curves)
    print("def calls : Nat :=", report["calls"])
    print("def tokens : Nat :=", report["tokens"])
    print("end Published")


if __name__ == "__main__":
    emit()

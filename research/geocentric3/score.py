"""Compose all report-to-decision paths and check exact table separation."""
import csv
from itertools import product
import json
import sys

from . import panel as p

RAW = p.HERE / "panel.csv"
TRI = range(3)


def decode(path):
    votes = [{} for _ in p.ARMS]
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("schema")
        for row, (s, key, task, r, msg) in zip(rows, p.schedule(), strict=True):
            if len(row) != len(p.HEADER) or row[:5] != [str(s), key, task, str(r), p.digest(msg)]:
                raise ValueError("prompt binding")
            for j, arm in enumerate(votes):
                values = list(map(int, row[5+3*j:8+3*j]))
                d = max(TRI, key=values.__getitem__)
                arm[s, key, task, r] = d if task == "copy" else (d-r) % 3
    return votes


def oracle(c):
    """Enumerate distinct laws and compare their actual transcripts."""
    i, x, y = c.coords
    laws = set(c.old)
    if c.g[i] == c.old[0][i] and c.g[x] <= c.g[y]:
        laws.add(c.g)
    match = 2 if len(laws) == 2 else [v[c.b] for v in c.old].index(c.g[c.b])
    if match != p.verify(c)[0]:
        raise ValueError("collision checker disagreement")
    extra = [()] + [(j,) for j in TRI if j != c.b]
    feasible = [(len(e), d) for d, e in enumerate(extra)
                if len({tuple(w[j] for j in (c.b, *e)) for w in laws}) == len(laws)]
    return match, min(feasible)[1]


def compare(first, second):
    return (sum(b and not a for a, b in zip(first, second, strict=True)),
            sum(a and not b for a, b in zip(first, second, strict=True)))


def outcome(c, v):
    partner, target = oracle(c)

    def get(task):
        return [v[c.seat, c.key, task, r] for r in TRI]

    audits = get("audit")
    branches = [get(f"act{j}") for j in range(4)]
    ordinary = [branches[a][r] == target for a, r in product(audits, TRI)]
    corrected = [d == target for d in branches[partner]]
    worked = [d == target for d in branches[3]]
    gain, loss = compare(ordinary, corrected * 3)
    trace_gain, trace_loss = compare(corrected, worked)
    wrong = [(branches[j][r], branches[partner][r])
             for j in TRI if j != partner for r in TRI]
    audit = audits.count(partner)
    return dict(audit=audit, ordinary=sum(ordinary), corrected=sum(corrected),
                worked=sum(worked), all_audit=int(audit == 3), all_ordinary=int(all(ordinary)),
                all_corrected=int(all(corrected)), all_worked=int(all(worked)),
                unaided_joint=int(audit == 3 and all(ordinary)),
                correction_gains=gain, correction_losses=loss,
                trace_gains=trace_gain, trace_losses=trace_loss,
                wrong_report_hits=sum(d == target for d, _ in wrong),
                report_changes=sum(d != t for d, t in wrong),
                harm=sum(d != target and t == target for d, t in wrong),
                help=sum(d == target and t != target for d, t in wrong))


def copies(s, v):
    return sum(v[s, "control", "copy", r] == r for r in TRI)


def totals(rows):
    return dict(n=len(rows), **{k: sum(r[k] for r in rows) for k in rows[0]})


def analyze(votes):
    data = {}
    for name, v in zip(p.ARMS, votes, strict=True):
        rows = {c: outcome(c, v) for c in p.cases()}
        groups = {key: totals([r for c, r in rows.items() if c.key.startswith(key)])
                  for key in ("own", "valid", "near")}
        roles = {}
        for s, seat in enumerate(p.SEATS):
            selected = [r for c, r in rows.items() if c.seat == s]
            roles[seat] = dict(copies=copies(s, v), cases=len(selected), **{
                k: copies(s, v) == 3 and all(r[k] for r in selected)
                for k in ("all_audit", "all_ordinary", "all_corrected", "all_worked", "unaided_joint")
            })
        data[name] = dict(groups=groups, roles=roles,
                          tape=next(r for c, r in rows.items() if c.seat == 3 and c.key == "own2"))
    roles = data["four"]["roles"].values()
    verdict = ("supports" if any(r["all_worked"] for r in roles) else
               "refutes" if any(r["copies"] == 3 for r in roles) else "inconclusive")
    return dict(verdict=verdict, arms=data)


def emit(votes):
    for j, v in enumerate(votes):
        print(j, "".join(map(str, v.values())))
        for c in p.cases():
            print(c.seat, c.key, *oracle(c), *outcome(c, v).values())
        for s in range(6):
            print(s, copies(s, v), int(copies(s, v) == 3 and all(
                outcome(c, v)["all_worked"] for c in p.cases() if c.seat == s)))
    print(analyze(votes)["verdict"])


if __name__ == "__main__":
    panel = decode(RAW)
    if sys.argv[1:] == ["--lean"]:
        emit(panel)
    else:
        print(json.dumps(analyze(panel), indent=2))

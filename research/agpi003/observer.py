"""Raw digits to matched three-class answers. Read-only replay."""
import csv
import json
from pathlib import Path

from . import panel as p

HERE = Path(__file__).parent


def load(path):
    answers = {}
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows,None)!=p.HEADER:
            raise ValueError("header")
        for row,(s,r,t,msg) in zip(rows,p.schedule(),strict=True):
            if len(row)!=14 or row[:4]!=[str(s),str(r),t,p.digest(msg)]:
                raise ValueError("prompt")
            values = list(map(int,row[4:]))
            if list(map(str,values))!=row[4:]:
                raise ValueError("noncanonical score")
            answers[s,r,t] = values.index(max(values[:3]))
    return answers


def evaluate(a):
    roles = {}
    for s,name in enumerate(p.SEATS):
        row = {"copy":sum(a[s,r,"copy"]==r for r in range(3))}
        for mode in ("derive","given"):
            blocks = [[(a[s,r,mode+str(i)]-r)%3+1 for i in range(3)] for r in range(3)]
            row[mode] = dict(correct=[sum(b[i]==i+1 for b in blocks) for i in range(3)],
                             complete=blocks.count([1,2,3]),
                             constant=sum(len(set(b))==1 for b in blocks),
                             blocks=blocks)
        roles[name] = row
    controls = [v for v in roles.values() if v["copy"]==3 and v["given"]["complete"]==3]
    passes = sum(v["derive"]["complete"]==3 for v in controls)
    verdict = "supports" if passes else "refutes" if controls else "inconclusive"
    totals = {"copies":sum(row["copy"] for row in roles.values())}
    for arm in ("derive","given"):
        totals[arm] = {k:sum(v[arm][k] for v in roles.values()) for k in ("complete","constant")}
        totals[arm]["correct"] = list(map(sum,zip(*(v[arm]["correct"] for v in roles.values()))))
    return dict(verdict=verdict,controls=len(controls),passes=passes,totals=totals,roles=roles)


if __name__=="__main__":
    print(json.dumps(evaluate(load(HERE/"observations.csv")),indent=2))

"""Read the frozen panel. Key each trace from its block variances."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

from . import panel as p, scale

HERE = Path(__file__).parent
BINARY = ("derive","survive")
AUX = dict(prefix4=0,prefix8=1,local=1,echo=0,cancel=1,offset=0)


def width(name):
    return 9 if name.startswith(("copy","first","givenfirst")) else 2


def load(path):
    data = [{} for _ in p.SEATS]
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows,None)!=p.HEADER:
            raise ValueError("header")
        for row,(seat,block,name,msg) in zip(rows,p.schedule(),strict=True):
            if len(row)!=14 or row[:4]!=[str(seat),str(block),name,p.digest(msg)]:
                raise ValueError("prompt mismatch")
            scores = list(map(int,row[4:]))
            if list(map(str,scores))!=row[4:]:
                raise ValueError("noncanonical digits")
            data[seat][name] = scores.index(max(scores[:width(name)]))
    return data


def labels():
    by_trace = {scale.trace(w):(scale.first(scale.trace(w)),int(scale.limit(w)!=12))
                for w in scale.PROFILES}
    return [by_trace[tuple(p.trace(*case))] for case in p.CASES]


def evaluate(a,keys):
    copies = sum(a[f"copy{i}"]==i for i in range(9))
    given = sum(a[f"given{m}{v}"]==v for m,v in p.CONTROL)
    aux = [int(a[k]==v) for k,v in AUX.items()]
    predictions = [[a[f"{m}{i}"] for m in ("first",*BINARY)] for i in range(len(keys))]
    first = [row[0]==key[0] for row,key in zip(predictions,keys,strict=True)]
    arms = {}
    for t,arm in enumerate(BINARY,1):
        correct = [row[t]==key[1] for row,key in zip(predictions,keys,strict=True)]
        arms[arm] = dict(hits=sum(correct),joint=sum(x and y for x,y in zip(first,correct)),
                         pairs=sum(correct[i] and correct[i+1] for i in range(1,33,2)),
                         yes=sum(row[t] for row in predictions))
    control = copies==9 and given==5
    perfect = all(item["joint"]==33 for item in arms.values())
    return dict(copies=copies,given=given,control=control,passed=control and perfect and all(aux),
                first=sum(first),index_histogram=dict(sorted(Counter(x[0] for x in predictions).items())),
                aux=aux,changed=sum(u!=v for _,u,v in predictions),arms=arms,
                predictions=predictions)


def report(path):
    keys = labels()
    roles = {s:evaluate(a,keys) for s,a in zip(p.SEATS,load(path),strict=True)}
    totals = {n:sum(v[n] for v in roles.values())
              for n in ("copies","given","control","passed","first","changed")}
    totals["aux"] = dict(zip(AUX,map(sum,zip(*(v["aux"] for v in roles.values())))))
    for arm in BINARY:
        totals[arm] = {n:sum(v["arms"][arm][n] for v in roles.values())
                       for n in ("hits","joint","pairs","yes")}
    verdict = "supports" if totals["passed"] else "refutes" if totals["control"] else "inconclusive"
    baseline = dict(first=max(Counter(t for t,_ in keys).values()),
                    always_yes=sum(v for _,v in keys),always_no=sum(1-v for _,v in keys),
                    matched_pairs=0)
    return dict(verdict=verdict,totals=totals,constant_per_role=baseline,roles=roles)


if __name__=="__main__":
    result = report(HERE/"panel.csv")
    if sys.argv[1:]==["--lean"]:
        for i,v in enumerate(result["roles"].values()):
            print(i,v["copies"],v["given"],v["first"],*v["aux"],v["changed"],
                  *(n for arm in BINARY for n in v["arms"][arm].values()),
                  "".join(str(n) for row in v["predictions"] for n in row))
    else:
        print(json.dumps(result,indent=2))

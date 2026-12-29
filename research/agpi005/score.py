"""Replay frozen digit logits. Construct partitions from local answers only."""
import csv
from itertools import product
import json
from pathlib import Path
import sys

from . import panel as p
from .universe import feasible, edges

HERE = Path(__file__).parent
ARMS = ("given","raw","sets","must","pair","decoy")


def width(name):
    return 10 if name.startswith(("copy","shape")) else 2


def load(path):
    data = [{} for _ in p.SEATS]
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows,None)!=p.HEADER:
            raise ValueError("header")
        for row,(s,r,name,msg) in zip(rows,p.schedule(),strict=True):
            if len(row)!=14 or row[:4]!=[str(s),str(r),name,p.digest(msg)]:
                raise ValueError("prompt mismatch")
            scores = list(map(int,row[4:]))
            if list(map(str,scores))!=row[4:]:
                raise ValueError("noncanonical digits")
            digit = scores.index(max(scores[:width(name)]))
            data[s][r,name] = digit ^ r
    return data


def shape(record):
    b,c,d = record
    (solution,) = [h for h in p.options(b,c) if c*2**h[0]==d]
    return solution


def key():
    answers = {"given0":0,"given1":1}
    for i,trial in enumerate(p.TRIALS):
        answers[f"raw{i}"]=answers[f"sets{i}"]=int(bool(feasible(trial)))
        if i<3:
            pairs = product(*(p.options(*t) for t in trial))
            answers[f"must{i}"] = int(all(l==r for l,r in pairs))
    for name,l,r in p.pair_tasks():
        answers[name] = int(shape(l)==shape(r))
    return answers


def binary(a):
    targets = key()
    hits,stable = {},{}
    for arm in ARMS:
        names = [t for t in targets if t.startswith(arm)]
        hits[arm] = [sum(a[r,t]==targets[t] for t in names) for r in range(2)]
        stable[arm] = sum(a[0,t]==a[1,t] for t in names)
    transitions = {arm:[int(all(a[r,arm+str(i)] for i in range(3)) and
                             not a[r,arm+"3"]) for r in range(2)]
                   for arm in ("raw","sets")}
    repairs = {arm:[int(all(a[r,arm+str(i)] for i in range(4,7)))
                    for r in range(2)] for arm in ("raw","sets")}
    partitions = []
    for r in range(2):
        exact = invalid = merges = splits = 0
        codes = []
        for bits in product(range(2),repeat=3):
            truth = edges([shape(p.full(i,b)) for i,b in enumerate(bits)])
            votes = tuple(a[r,f"pair{i}{j}{bits[i]}{bits[j]}"] for i,j in p.PAIRS)
            codes.append("".join(map(str,votes)))
            exact+=votes==truth
            invalid+=sum(votes)==2
            merges+=sum(x>y for x,y in zip(votes,truth))
            splits+=sum(x<y for x,y in zip(votes,truth))
        partitions.append(dict(exact=exact,nontransitive=invalid,false_merge=merges,
                               false_split=splits,codes=codes))
    return dict(hits=hits,stable=stable,transitions=transitions,repairs=repairs,
                partitions=partitions,all_correct=all(a[r,t]==v for t,v in targets.items()
                                                      for r in range(2)))


def role(a):
    copies = sum(a[0,"copy"+str(i)]==i for i in range(7))
    choices,truth = [],[]
    for i,j in product(range(3),range(2)):
        choices.append(tuple(a[0,f"shape{i}{j}{q}"] for q in "pk"))
        truth.append(shape(p.full(i,j)))
    ph,kh = [sum(x[i]==y[i] for x,y in zip(choices,truth)) for i in range(2)]
    joint = sum(x==y for x,y in zip(choices,truth))
    result = binary(a)
    control = copies==7 and result["hits"]["given"]==[2,2]
    return dict(copies=copies,p=ph,k=kh,joint=joint,choices=choices,control=control,
                passed=control and joint==6 and result["all_correct"],**result)


def report(path):
    roles = {s:role(a) for s,a in zip(p.SEATS,load(path),strict=True)}
    totals = {n:sum(a[n] for a in roles.values())
              for n in ("copies","p","k","joint","control","passed")}
    for field in ("hits","stable","transitions","repairs"):
        totals[field] = {arm:sum(a[field][arm] if field=="stable" else sum(a[field][arm])
                                  for a in roles.values()) for arm in next(iter(roles.values()))[field]}
    totals["partitions"] = {n:sum(b[n] for a in roles.values() for b in a["partitions"])
                            for n in ("exact","nontransitive","false_merge","false_split")}
    baseline = {f"{typ}{v}":binary({(r,t):v if typ=="semantic" else v^r
                                     for t in key() for r in range(2)})
                for typ in ("semantic","digit") for v in range(2)}
    verdict = "supports" if totals["passed"] else "refutes" if totals["control"] else "inconclusive"
    return dict(verdict=verdict,totals=totals,roles=roles,baselines=baseline)


def line(i,a):
    return " ".join(map(str,[i,a["copies"],a["p"],a["k"],a["joint"],
                             *(x for arm in ARMS for x in a["hits"][arm]),
                             *(a["stable"][arm] for arm in ARMS),
                             *(x for f in ("transitions","repairs")
                               for arm in ("raw","sets") for x in a[f][arm]),
                             *(x for b in a["partitions"] for x in b["codes"])]))


if __name__=="__main__":
    result = report(HERE/"panel.csv")
    if sys.argv[1:]==["--lean"]:
        for i,a in enumerate(result["roles"].values()):
            print(line(i,a))
    else:
        print(json.dumps(result,indent=2))

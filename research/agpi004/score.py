"""Replay first-line proposals and initial digit logits. Never execute text."""
import csv
import json
from pathlib import Path
import re
import sys

from research.agpi002.score import parse, value
from . import panel as p
from .discovery import GAINS, SHAPES, identify, step

HERE = Path(__file__).parent


def load(path):
    answer = [{} for _ in p.SEATS]
    with path.open(newline="") as f:
        rows = csv.reader(f)
        if next(rows,None) != p.HEADER:
            raise ValueError("header")
        for row, (s,t,width,msg) in zip(rows,p.schedule(),strict=True):
            if len(row)!=15 or row[:4]!=[str(s),t,str(width),p.digest(msg)]:
                raise ValueError("wrong record")
            logits = list(map(int,row[4:14]))
            if list(map(str,logits))!=row[4:14] or not re.fullmatch("h([0-9a-f]{2})*",row[-1]):
                raise ValueError("noncanonical readout")
            if width:
                if row[-1]!="h":
                    raise ValueError("unexpected generation")
                answer[s][t] = logits.index(max(logits[:width]))
            else:
                answer[s][t] = bytes.fromhex(row[-1][1:])
    return answer


def shear(power,k):
    if (power,k) in SHAPES:
        return {(0,1):1, (power,0):k}
    return None


def assess(poly,key):
    if poly is None or poly.get((0,1))!=1 or any(
            j!=0 or i>3 for i,j in poly if (i,j)!=(0,1)):
        return (0,0,0)
    # At (3,1) use one new B reading and undo z'=B*z at x'=6.
    hits = sum(b*value(poly,3,1)-value(poly,6,0)==step(b,*key,3,1)[1]
               for b in GAINS)
    return (1,int(poly==shear(*key)),hits)


def role(a):
    keys = [identify(obs) for obs in p.READINGS]
    copies = sum(a[f"copy{i}"]==i for i in range(1,7))
    echo = parse(a["echo"])==shear(2,5)
    counts = [a[t] for t in ("new","reuse")]
    given = [a[t] for t in ("newGiven","reuseGiven")]
    slots = [(a[f"p{i}"],a[f"k{i}"]) for i in range(6)]
    p_hits,k_hits = (sum(x[j]==y[j] for x,y in zip(slots,keys,strict=True)) for j in (0,1))
    free = [parse(a[f"free{i}"]) for i in range(6)]
    channels = {}
    for name,polys in (("free",free),("slots",[shear(*s) for s in slots])):
        rows = [assess(x,y) for x,y in zip(polys,keys,strict=True)]
        valid,exact,hits = map(sum,zip(*rows))
        channels[name] = dict(parsed=sum(x is not None for x in polys),valid=valid,
                              exact=exact,transfers=hits,rows=rows)
    control = copies==6 and given==[3,1]
    passed = control and counts==[3,1] and any(
        v["exact"]==6 and v["transfers"]==96 and (n=="slots" or echo)
        for n,v in channels.items())
    return dict(copies=copies,echo=echo,counts=counts,given=given,proposals=slots,
                p_hits=p_hits,k_hits=k_hits,channels=channels,control=control,passed=passed)


def report(path):
    roles = {s:role(a) for s,a in zip(p.SEATS,load(path),strict=True)}
    totals = {n:sum(r[n] for r in roles.values())
              for n in ("copies","echo","p_hits","k_hits","control","passed")}
    for arm in ("counts","given"):
        totals[arm] = [sum(r[arm][i]==key for r in roles.values())
                       for i,key in enumerate((3,1))]
    for name in ("free","slots"):
        totals[name] = {field:sum(r["channels"][name][field] for r in roles.values())
                        for field in ("parsed","valid","exact","transfers")}
    verdict = "supports" if totals["passed"] else "refutes" if totals["control"] else "inconclusive"
    return dict(verdict=verdict,totals=totals,roles=roles)


if __name__=="__main__":
    result = report(HERE/"panel.csv")
    if sys.argv[1:]==["--lean"]:
        for i,r in enumerate(result["roles"].values()):
            print(i,r["copies"],*r["counts"],*r["given"],r["p_hits"],r["k_hits"],
                  r["channels"]["slots"]["exact"],r["channels"]["slots"]["transfers"])
    else:
        print(json.dumps(result,indent=2))

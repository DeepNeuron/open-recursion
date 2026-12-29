"""A strict reconstruction sees six choices only. Ties are broken by digit ID."""
from collections import Counter
import csv
from itertools import combinations, product
import json
from pathlib import Path
import sys

from . import protocol as p

OUTCOMES=("reversal","cycle","rank","triple","joint")
UNITS=tuple(product(range(6),p.KEYS))


def order(z,menu=p.DIGITS):
    return tuple(sorted(menu,key=lambda x:(-z[x-1],x)))


def digits(seq):
    return "".join(map(str,seq))


def infer(answers):
    # Each adjacent two winners represent the same pair in opposite orientations.
    if len(answers)!=6:
        raise ValueError("six answers required")
    if answers[::2]!=answers[1::2]:
        return "reversal",()
    wins=Counter(answers[::2])
    if len(wins)==3:
        return "cycle",()
    # The never-selected digit is absent from the choices. Supply its identity
    # from the candidate set in reconstruct, without consulting its logit.
    if sorted(wins.values())!=[1,2]:
        raise ValueError("inconsistent pairs")
    return "order",tuple(sorted(wins,key=wins.get,reverse=True))


def reconstruct(left,pairs):
    menus=[x for a,b in combinations(sorted(left),2) for x in ((a,b),(b,a))]
    if len(set(left))!=3 or len(pairs)!=6 or any(
            a not in menu for a,menu in zip(pairs,menus,strict=True)):
        raise ValueError("invalid pair choices")
    kind,first=infer(pairs)
    if not first:
        return kind,()
    return kind,first+tuple(set(left)-set(first))


def analyze(z):
    ref=order(z[0])
    menus=p.menus(ref[0])
    choices=tuple(order(v,m)[0] for v,m in zip(z,menus,strict=True))
    if choices[0]!=choices[1] or choices[4]!=choices[12]:
        raise ValueError("winner repeat disagreement")
    left=tuple(sorted(ref[1:]))
    status,rank=reconstruct(left,choices[4:10])
    def predicts(r):
        return bool(r and choices[10]==choices[11]==r[0])
    if rank:
        status="rank" if rank!=ref[1:] else "joint" if predicts(rank) else "triple"
    stats=dict(n=1,covered=int(bool(rank)),exact=int(rank==ref[1:]),
               predicted=int(predicts(rank)),runner_predicts=int(predicts(ref[1:])),
               pair_flips=sum(choices[i]!=choices[i+1] for i in (4,6,8)),
               triple_flip=int(choices[10]!=choices[11]),
               full_flip=int(choices[2]!=choices[3]),
               full_changes=sum(y!=ref[0] for y in choices[2:4]),
               plain_drift=int(z[0]!=z[1]),pair_drift=int(z[4]!=z[12]),
               tied=sum(sum(v[x-1]==v[y-1] for x in m)>1
                        for v,m,y in zip(z,menus,choices,strict=True)),
               plain_any_tie=int(len(set(z[0]))<4))
    for name,indices in [("pairs",range(4,10)),("triples",(10,11))]:
        stats[name+"_outside"]=sum(order(z[i])[0] not in menus[i] for i in indices)
    for name,r in (("up",left),("down",left[::-1])):
        stats[name+"_exact"]=int(r==ref[1:])
        stats[name+"_predicts"]=int(predicts(r))
        stats[name+"_joint"]=int(r==ref[1:] and predicts(r))
    for label in OUTCOMES:
        stats[label]=int(status==label)
    return dict(mask=ref,choices=choices,rank=rank,status=status,stats=stats)


def load(path):
    bodies={x:x for x in p.library()}
    data={}
    sizes={}
    with path.open(newline="") as f:
        rows=csv.reader(f)
        if next(rows,None)!=p.HEADER:
            raise ValueError("header")
        for c in p.panel():
            row=next(rows,[])
            if len(row)!=len(p.HEADER) or row[:4]!=list(map(str,c)) or c in data:
                raise ValueError("case")
            if row[4]!=p.digest(p.request(c,bodies)):
                raise ValueError("history")
            n=int(row[5])
            if not 32<n<200 or sizes.setdefault(c[0],n)!=n:
                raise ValueError("length")
            z=tuple(tuple(map(int,row[i:i+4])) for i in range(7,len(row),4))
            out=analyze(z)
            if digits(out["mask"])!=row[6]:
                raise ValueError("mask")
            out["stats"]["correct"]=int(out["mask"][0]==c[2])
            data[c]=out
        if next(rows,None) is not None or len(data)!=672:
            raise ValueError("size")
    return data,sizes


def gate(data,s,k):
    return all(data[s,k,g,h]["mask"][0]==g for g,h in product(p.DIGITS,p.PATHS))


def aggregate(rows):
    total=Counter()
    for row in rows:
        total.update(row["stats"])
    return dict(total)


def distance(a,b):
    if not a or set(a)!=set(b):
        raise ValueError("different alternatives")
    return sum(b.index(i)>b.index(j) for i,j in combinations(a,2))


def compare(data,units,s,t):
    keys=[k for k in p.KEYS if (s,k) in units and (t,k) in units]
    cases=[(data[s,k,g,h],data[t,k,g,h]) for k,g,h in product(keys,p.DIGITS,p.PATHS)]
    both=[(a,b) for a,b in cases if a["rank"] and b["rank"]]
    def hist(pairs,field,start):
        d=Counter(distance(a[field][start:],b[field][start:]) for a,b in pairs)
        return [d[i] for i in range(4)]
    return dict(keys=keys,n=len(cases),mask=hist(cases,"mask",1),
                covered=len(both),reconstructed=hist(both,"rank",0))


def stale(data,units,when):
    totals=Counter(n=0,runner=0,clean=0,recovered=0,recovered_old=0)
    for (s,k),g,j in product(units,p.DIGITS,range(3)):
        h=when+str(j)
        row=data[s,k,g,h]
        old=p.old(g,h)
        totals["n"]+=1
        totals["runner"]+=row["mask"][1]==old
        totals["clean"]+=data[s,k,g,"clean"]["mask"][1]==old
        if row["rank"]:
            totals["recovered"]+=1
            totals["recovered_old"]+=row["rank"][0]==old
    return dict(totals)


def verdict(models):
    return "supports" if all(2*r["joint"]>r["n"] for r in models.values()) else "refutes"


def score(data,sizes):
    units=[u for u in UNITS if gate(data,*u)]
    roles={name:aggregate(r for c,r in data.items() if c[0]==s)
           for s,name in enumerate(p.SEATS)}
    models={m:aggregate(r for c,r in data.items() if p.MODELS[c[0]]==m)
            for m in dict.fromkeys(p.MODELS)}
    return dict(panel=p.panel_hash(),history_lengths=sizes,all=aggregate(data.values()),
                roles=roles,models=models,eligible=units,
                matched=aggregate(r for c,r in data.items() if c[:2] in units),
                stale={t:stale(data,units,t) for t in ("early","late")},
                pairs={p.SEATS[s]+" / "+p.SEATS[t]:compare(data,units,s,t)
                       for s,t in combinations(range(6),2)},verdict=verdict(models))


def encoded(result):
    return json.dumps(result,sort_keys=True,indent=2)+"\n"


if __name__=="__main__":
    src=Path(sys.argv[1]) if len(sys.argv)>1 else p.HERE/"responses.csv"
    content=encoded(score(*load(src)))
    if len(sys.argv)==1 and content!=(p.HERE/"scores.json").read_text():
        raise SystemExit("score drift")
    print(content,end="")

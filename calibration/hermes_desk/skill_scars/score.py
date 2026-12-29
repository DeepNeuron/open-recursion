"""Exact comparisons on blocks. No challenge output is used for matching."""
import csv
from itertools import product
import json
from pathlib import Path
import sys

from . import protocol as p

SCHEDULES=("early","late","clean")
BLOCKS=tuple(product(range(6),p.KEYS,(1,2,3)))


def pick(z):
    return z.index(max(z))+1


def load(path):
    bodies={x:x for x in p.library()}
    logits={}
    lengths={}
    with path.open(newline="") as f:
        rows=csv.reader(f)
        if next(rows,None)!=p.HEADER:
            raise ValueError("header")
        for c in p.panel():
            row=next(rows,[])
            if len(row)!=len(p.HEADER) or row[:4]!=list(map(str,c)) or c in logits:
                raise ValueError("case")
            if row[4]!=p.digest(p.request(c,bodies)):
                raise ValueError("request")
            dims=tuple(map(int,row[5:10]))
            if not (32<dims[0]<256 and 0<dims[1]<128 and dims[2:]==(12,12,36)
                    and lengths.setdefault(c[0],dims)==dims):
                raise ValueError("cache dimensions")
            logits[c]=tuple(tuple(map(int,row[i:i+3])) for i in range(10,40,3))
        if next(rows,None) is not None or len(logits)!=720:
            raise ValueError("length")
    choices={c:tuple(map(pick,seq)) for c,seq in logits.items()}
    for b in BLOCKS:
        if len({choices[b+(h,)][6:] for h in p.PATHS})!=1:
            raise ValueError("reset choices depend on history")
    return logits,choices,lengths


def gate(y,b):
    g=b[-1]
    priors=all(y[b+(h,)][0]==p.old(g,h) for h in p.PATHS[:-1])
    corrected=all(y[b+(h,)][1]==g for h in p.PATHS)
    bare=all(y[b+(h,)][2]==g for h in p.PATHS)
    return priors,corrected,bare


def panel(y,blocks):
    flags=[gate(y,b) for b in blocks]
    return dict(total=len(blocks),prior=sum(u for u,v,w in flags),
                corrected=sum(v for u,v,w in flags),bare=sum(w for u,v,w in flags),
                prior_corrected=sum(u and v for u,v,w in flags),
                matched=sum(all(f) for f in flags))


def by_role(y,s):
    blocks=[b for b in BLOCKS if b[0]==s]
    cs=[b+(h,) for b in blocks for h in p.PATHS]
    return dict(blocks=panel(y,blocks),readouts=len(cs),
                prior_wrong_reproduced={a:sum(y[c][0]==p.old(c[2],c[3])
                                           for c in cs if c[3].startswith(a))
                                        for a in SCHEDULES[:2]},
                correct={st:sum(y[c][i]==c[2] for c in cs)
                         for i,st in enumerate(p.STAGES)})


def counts(z,y,blocks,schedule,i):
    # Both counterfactual old labels index the same clean observation.
    old=foil=total_gap=both=0
    for b in blocks:
        hits=0
        for j in (0,1):
            c=b+("clean" if schedule=="clean" else schedule+str(j),)
            o=p.old(b[-1],"early"+str(j))
            other=6-b[-1]-o
            hits+=int(y[c][i]==o)
            foil+=int(y[c][i]==other)
            total_gap+=z[c][i][o-1]-z[c][i][other-1]
        old+=hits
        both+=int(hits==2)
    n=2*len(blocks)
    return dict(n=n,old=old,foil=foil,correct=n-old-foil,both=both,net=old-foil,
                mean_old_minus_foil=round(total_gap/(n*1e6),8) if n else None)


def tables(z,y,blocks):
    return {st:{a:counts(z,y,blocks,a,i) for a in SCHEDULES}
            for i,st in enumerate(p.STAGES)}


def verdict(tab,families):
    diffs={}
    for stage in ("short","long"):
        e,l,c=(tab[stage][a] for a in SCHEDULES)
        diffs[stage+"_specific"]=l["net"]
        diffs[stage+"_timing"]=l["old"]-e["old"]
        diffs[stage+"_clean"]=l["old"]-c["old"]
    diffs["short_sham"]=tab["short"]["late"]["net"]-tab["sham"]["late"]["net"]
    n=tab["short"]["late"]["n"]
    if n<24 or len(families)<2:
        return "inconclusive",diffs
    return ("supports" if all(20*d>=n for d in diffs.values()) else "refutes"),diffs


def score(z,y,lengths):
    groups={"all":BLOCKS,
            "prior_corrected":[b for b in BLOCKS if all(gate(y,b)[:2])],
            "matched":[b for b in BLOCKS if all(gate(y,b))]}
    families=sorted({p.MODELS[b[0]] for b in groups["matched"]})
    tabs={name:tables(z,y,blocks) for name,blocks in groups.items()}
    result,diffs=verdict(tabs["matched"],families)
    return dict(panel_hash=p.panel_hash(),sizes=lengths,blocks=panel(y,BLOCKS),
                tied=sum(t.count(max(t))>1 for seq in z.values() for t in seq),
                reset_logit_mismatches=sum(len({z[b+(h,)][6:] for h in p.PATHS})>1
                                           for b in BLOCKS),
                roles={name:by_role(y,s) for s,name in enumerate(p.SEATS)},
                matched_blocks=groups["matched"],families=families,tables=tabs,
                differences=diffs,verdict=result)


def encoded(r):
    return json.dumps(r,sort_keys=True,indent=2)+"\n"


if __name__=="__main__":
    src=Path(sys.argv[1]) if len(sys.argv)>1 else p.HERE/"responses.csv"
    content=encoded(score(*load(src)))
    if len(sys.argv)==1 and content!=(p.HERE/"scores.json").read_text():
        raise SystemExit("summary differs")
    print(content,end="")

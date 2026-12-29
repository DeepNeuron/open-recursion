"""Second implementation. String windows, equation vectors and integer masks.
No imports from the proposer, driver or instruments. Same author and dataset.
"""
import csv
import json
from functools import lru_cache
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAIRS = list(product(range(8), repeat=2))
TARGET = [a+b for a,b in PAIRS]


@lru_cache(maxsize=8192)
def simulate(t):
    values, paths = [], []
    for a,b in PAIRS:
        history = "000"
        digits = ""
        path = []
        for x,y in zip(f"{a:04b}"[::-1],f"{b:04b}"[::-1]):
            j = int(history+x+y, 2)
            path.append(j)
            digits = t[j]+digits
            history = x+y+t[j]
        values.append(int(digits,2))
        paths.append(path)
    return values, paths


def law(t):
    values,_ = simulate(t)
    m = [[values[8*i+j] & 7 for j in range(8)] for i in range(8)]
    good = [m[a][b]==m[b][a] for a,b in PAIRS]
    good.extend(m[m[a][b]][c]==m[a][m[b][c]] for a,b in PAIRS for c in range(8))
    return int("".join(str(int(x)) for x in good),2)


def mutate(t,j):
    return format(int(t,2) ^ (1 << (31-j)), "032b")


def truths(t):
    v,_ = simulate(t)
    return {i for i in range(64) if v[i]==TARGET[i]}


def verify(data):
    with (ROOT/'frozen.csv').open() as f:
        rows=list(csv.reader(f))[1:]
    expected={"/".join(row[:3]):row[3] for row in rows}
    assert data["runs"]==expected and len(expected)==len(rows)==152
    assert set(expected.values())==set(data["records"])
    # Distinct reference derived from carry states, outside the simulator.
    g="".join(str(((i&1)^((i>>1)&1)) ^ int((i>>2) in (2,4,6,7))) for i in range(32))
    assert simulate(g)[0]==TARGET

    def diff(old,new):
        x,y=truths(old),truths(new)
        a,b=int(old,2)^int(g,2),int(new,2)^int(g,2)
        return [len(y-x),len(x-y),(a & ~b).bit_count(),(b & ~a).bit_count()]

    for t,r in data["records"].items():
        base=law(t)
        assert r["initial"]==[len(truths(t)),576-base.bit_count(),sum(i!=j for i,j in zip(t,g))]
        assert len(r["toggles"])==32
        scores=[]
        for k in range(32):
            u=mutate(t,k)
            assert r["toggles"][k]==diff(t,u)
            mask=law(u)
            scores.append([k,576-mask.bit_count(),(base & ~mask).bit_count(),*diff(t,u)])
        for arm in ("raw","protected"):
            best=[None,r["initial"][1],0,0,0,0,0]
            for choice in scores:
                if choice[1]<best[1] and (arm=="raw" or choice[2]==0):
                    best=choice
            assert r[arm]==best

        known=set()
        now=t
        calls=edits=0
        for a,b,width,k,*changes in r["steps"]:
            assert len(known)<32
            vals,paths=simulate(now)
            pick=min(range(64),key=lambda j:(-len(set(paths[j])-known),j))
            assert (a,b)==PAIRS[pick]
            discrepancy=vals[pick]^TARGET[pick]
            first=(discrepancy & -discrepancy).bit_length()
            assert width==(first or 4)
            assert k==(paths[pick][first-1] if first else None)
            after=now if not first else mutate(now,k)
            assert changes==diff(now,after)
            known.update(paths[pick][:width])
            assert all(after[j]==g[j] for j in known)
            now=after
            calls+=width
            edits+=bool(first)
        assert (r["calls"],r["edits"],r["exact"])==(calls,edits,now==g)
        assert len(known)==32 and calls<=512 and edits<=32 and now==g

    paths=simulate(g)[1]
    i=max(range(64),key=lambda j:len(set(paths[j])))
    k=paths[i][0]
    assert data["attacks"]["inverted_first"]==[*PAIRS[i],k,*diff(g,mutate(g,k))]
    assert data["attacks"]["zero"]==[576-law("0"*32).bit_count(),len(truths("0"*32))]
    return len(data["records"])


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    print("Verified unique tables:",verify(json.loads((ROOT/"report.json").read_text())))

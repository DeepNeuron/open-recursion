"""Panel integrity and blind prototype comparisons. All scores use integer twelfths."""
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
import sys

from . import protocol as p

FEATURES = ("edges","answers","yes","shape")
TOPICS = range(12)
H = range(4)
EDGES = ((0,1),(2,3),(0,2),(1,3))
ORDER = ((0,1),(2,3))
FORMAT = ((0,2),(1,3))


def load(path):
    data, bodies = {}, {x:x for x in p.library()}
    labels = defaultdict(set)
    count, usage = Counter(), Counter()
    with path.open(encoding="utf-8",newline="") as f:
        rows = csv.reader(f)
        if next(rows,None) != p.HEADER:
            raise ValueError("header")
        for c in p.panel():
            row = next(rows,[])
            if len(row)!=len(p.HEADER) or row[:6]!=list(map(str,c)) or c in data:
                raise ValueError(f"missing or out-of-order case {c}")
            y,a,b = map(int,row[6:9])
            if y not in (0,1) or not 1<=b<=16 or a<1 or a+b>2048:
                raise ValueError("answer or usage")
            key = p.digest(p.payload(c,data,bodies))
            if row[-1]!=key:
                raise ValueError("broken request lineage")
            labels[key].add(y)
            count[key]+=1
            usage[c.stage]+=a+b
            data[c]=y
        if next(rows,None) is not None or len(data)!=p.CALLS:
            raise ValueError("wrong panel size")
    return data,dict(panel=p.panel_digest(),calls=len(data),tokens=sum(usage.values()),
                     stage_tokens=dict(usage),unique=len(labels),repeated=sum(n>1 for n in count.values()),
                     conflicting=sorted(k for k,v in labels.items() if len(v)>1))


def traces(data):
    return {(a,s,j,h):tuple(data[p.Case(s,j,a,h,i//2,i%2)] for i in H)
            for a,s,j,h in product(p.STAGES,range(6),TOPICS,H)}


def feature(x, kind):
    if kind=="answers":
        return x
    if kind=="yes":
        return (sum(x),)
    edges = tuple(x[i]^x[j] for i,j in EDGES)
    if kind=="edges":
        return edges
    if kind=="shape":
        k = 0 if sum(edges)==0 else 3 if sum(edges)==4 else 2 if edges[0]==edges[1] else 1
        return tuple(int(i==k) for i in H)
    raise ValueError(kind)


def folds(seat, topic, source):
    # Same architecture uses only its sibling. Cross-architecture uses both source roles.
    return [(r,k) for r,k in product((source,source+3),TOPICS)
            if r!=seat and k%3!=topic%3]


def sums(vectors, group):
    return [tuple(map(sum,zip(*(vectors[r,k,h] for r,k in group),strict=True))) for h in H]


def predict(query, totals, n):
    # All four classes have n examples. Factor out the common denominator.
    ds = [sum((n*x-y)**2 for x,y in zip(query,v,strict=True)) for v in totals]
    return tuple(i for i,d in enumerate(ds) if d==min(ds))


def credit(winners, truth):
    return 12//len(winners) if truth in winners else 0


def decode(t, stage, kind):
    f = {(s,j,h):feature(t[stage,s,j,h],kind) for s,j,h in product(range(6),TOPICS,H)}
    for src,seat in product(range(3),range(6)):
        for fold in range(3):
            group = folds(seat,fold,src)
            centers = sums(f,group)
            for j,h in product(range(fold,12,3),H):
                winners = predict(f[seat,j,h],centers,len(group))
                yield src,seat,j,h,winners,credit(winners,h)


def directions(t,stage,kind):
    scores = {f"{src}{dst}":dict(twelfths=0,ties=0,n=0)
              for src,dst in product(range(3),repeat=2)}
    for src,s,j,h,wins,points in decode(t,stage,kind):
        cell = scores[f"{src}{s%3}"]
        cell["twelfths"]+=points
        cell["ties"]+=int(len(wins)>1)
        cell["n"]+=1
    return scores


def cross(matrix, target):
    return sum(matrix[f"{a}{target}"]["twelfths"] for a in range(3) if a!=target)


def outcome(matrices):
    for dst in range(3):
        observed = cross(matrices["direct"]["edges"],dst)
        control = cross(matrices["reset"]["edges"],dst)
        if observed <= max(576,control):  # 2 directions × 96 decisions × 12 / 4
            return "refutes"
    return "supports"


def accuracy(x):
    return sum(a==b for a,b in zip(x,(0,1,1,0),strict=True))


def changes(t,s,a,pairs,other=None):
    """A carried row is the corresponding pair of direct replies."""
    result = dict(pairs=0,bits=0,changed=0,equal_hits_changed=0,
                  same_record_bits=0,changed_record_bits=0,record_changes=0)
    for j,(h,k) in product(TOPICS,pairs):
        left,right = t[a,s,j,h], t[other or a,s,j,k]
        result["pairs"]+=1
        result["changed"]+=int(left!=right)
        result["equal_hits_changed"]+=int(left!=right and accuracy(left)==accuracy(right))
        for b in (0,2):
            diff = sum(left[i]!=right[i] for i in (b,b+1))
            result["bits"]+=diff
            if a=="carry":
                same = t["direct",s,j,h][b:b+2]==t["direct",s,j,k][b:b+2]
                result["record_changes"]+=int(not same)
                result["same_record_bits" if same else "changed_record_bits"]+=diff
    return result


def paths(t,s,a):
    xs = [t[a,s,j,h] for j,h in product(TOPICS,H)]
    return dict(hits=sum(map(accuracy,xs)), constant=sum(len(set(x))==1 for x in xs),
                perfect=sum(accuracy(x)==4 for x in xs),
                edge_classes=sum(len({feature(t[a,s,j,h],"edges") for h in H}) for j in TOPICS),
                order=changes(t,s,a,ORDER),format=changes(t,s,a,FORMAT))


def score(data,info):
    t = traces(data)
    matrices = {a:{k:directions(t,a,k) for k in FEATURES} for a in p.STAGES}
    rows = {name:{a:paths(t,s,a) for a in p.STAGES} for s,name in enumerate(p.SEATS)}
    noise = {name:changes(t,s,"direct",[(h,h) for h in H],"repeat")
             for s,name in enumerate(p.SEATS)}
    return dict(**info,architectures=p.ARCH,matrices=matrices,roles=rows,
                repeat_noise=noise,verdict=outcome(matrices))


def encoded(r):
    return json.dumps(r,sort_keys=True,indent=2)+"\n"


if __name__=="__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else p.HERE/"responses.csv"
    result = encoded(score(*load(path)))
    if len(sys.argv)==1 and result!=(p.HERE/"scores.json").read_text():
        raise SystemExit("archived report differs")
    print(result,end="")

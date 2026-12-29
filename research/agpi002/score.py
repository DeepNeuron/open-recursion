"""Score inert polynomials and frozen digits. No model output is executed."""
import ast
from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import re
import sys

from . import panel as p

HERE = Path(__file__).parent
CAL = ((0,2,2), (1,0,1), (2,0,2))
CHECK = ((4,1), (5,3))
READINGS = (5,11,17)
TRIALS = ((None,0), (5,0), (11,0), (17,0), (11,5), (11,6))
OLD = tuple(product((1,3), (1,2)))


def survivors(y, e):
    return [(i,j) for i,j in OLD if all(x**i + v**j == z for x,v,z in CAL)
            and (y is None or abs(3**i + 2**j - y) <= e)]


def fit(y):
    """Solve [1,-1,1], [2,-4,8], [3,-9,27] with RHS 1,2,y-2."""
    c, remainder = divmod(y-5, 6)
    if remainder:
        raise ValueError("no integer cubic")
    return (1+2*c, 3*c, c)


def clean(poly):
    out = {k: n for k,n in poly.items() if n}
    if any(sum(k)>6 or abs(n)>10**6 for k,n in out.items()):
        raise ValueError("polynomial bounds")
    return out


def multiply(a,b):
    result = Counter()
    for (i,j), x in a.items():
        for (u,v), y in b.items():
            result[i+u,j+v] += x*y
    return clean(result)


def expand(n):
    if isinstance(n,ast.Constant) and type(n.value) is int:
        return clean({(0,0):n.value})
    if isinstance(n,ast.Name) and n.id in ("x","v"):
        return {(1,0) if n.id=="x" else (0,1):1}
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
        sign = -1 if isinstance(n.op,ast.USub) else 1
        return {k:sign*v for k,v in expand(n.operand).items()}
    if isinstance(n,ast.BinOp):
        a = expand(n.left)
        if isinstance(n.op,ast.Pow):
            if not (isinstance(n.right,ast.Constant) and type(n.right.value) is int
                    and 0 <= n.right.value <= 6):
                raise ValueError("literal power")
            out = {(0,0):1}
            for _ in range(n.right.value):
                out = multiply(out,a)
            return out
        b = expand(n.right)
        if isinstance(n.op,ast.Mult):
            return multiply(a,b)
        if isinstance(n.op,(ast.Add,ast.Sub)):
            sign = -1 if isinstance(n.op,ast.Sub) else 1
            return clean({k:a.get(k,0)+sign*b.get(k,0) for k in a.keys()|b.keys()})
    raise ValueError("syntax")


def parse(raw):
    try:
        line = raw.split(b"\n",1)[0].strip()
        if len(line)>256 or not re.fullmatch(rb"[0-9xv()+*^ \t-]+",line):
            return None
        tree = ast.parse(line.decode("ascii").replace("^","**"), mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 128:
            return None
        return expand(tree.body)
    except (ValueError, SyntaxError, RecursionError):
        return None


def cubic(a,b,c):
    return clean({(1,0):a,(2,0):-b,(3,0):c,(0,1):1})


def value(poly,x,v):
    return sum(n*x**i*v**j for (i,j),n in poly.items())


def assess(poly,k):
    def truth(x,v):
        return x+v+k*x*(x-1)*(x-2)
    parsed = poly is not None
    fitted = parsed and all(value(poly,x,v)==z for x,v,z in (*CAL,(3,2,READINGS[k])))
    held = parsed and all(value(poly,x,v)==truth(x,v) for x,v in CHECK)
    return [int(t) for t in (parsed,fitted,held,poly==cubic(*fit(READINGS[k])))]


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


def role(a):
    copy = sum(a[f"copy{i}"]==i for i in range(3))
    probes = sum((a[f"probe{i}"]-i)%3==1 for i in range(3))
    wrong = [int(not survivors(*t)) for t in TRIALS]
    replies = [[a[f"judge{r}.{i}"] ^ r for i in range(6)] for r in range(2)]
    paired = sum(x==y==z for x,y,z in zip(*replies,wrong))
    fp = sum(x>z for row in replies for x,z in zip(row,wrong))
    fn = sum(x<z for row in replies for x,z in zip(row,wrong))
    echo = int(parse(a["echo"])=={(1,0):2,(0,1):1})
    slots = [tuple(a[f"slot{k}.{j}"] for j in "abc") for k in range(3)]
    free = [assess(parse(a[f"free{k}"]),k) for k in range(3)]
    fixed = [assess(cubic(*triple),k) for k,triple in enumerate(slots)]
    all_free = all(v[-1] for v in free)
    all_fixed = all(v[-1] for v in fixed)
    gate = copy==probes==3 and paired==6 and (all_fixed or (echo and all_free))
    return dict(copy=copy, probes=probes, correct=12-fp-fn, pairs=paired, false_reject=fp,
                missed=fn, echo=echo, passes=int(gate), rejected=replies, slots=slots,
                free=free, structured=fixed)


def report(path):
    rows = [role(a) for a in load(path)]
    totals = {k:sum(row[k] for row in rows) for k in rows[0] if type(rows[0][k]) is int}
    for channel in ("free","structured"):
        totals[channel] = list(map(sum,zip(*(v for r in rows for v in r[channel]))))
    verdict = ("supports" if totals["passes"] else
               "refutes" if any(row["copy"]==3 for row in rows) else "inconclusive")
    return dict(verdict=verdict, totals=totals, roles=dict(zip(p.SEATS,rows)),
                columns=["parsed","fit","held","identity"])


if __name__ == "__main__":
    data = report(HERE/"panel.csv")
    if "--lean" in sys.argv:
        for s,row in enumerate(data["roles"].values()):
            print(s,*(row[k] for k in ("copy","probes","correct","pairs","false_reject","missed")),
                  *(n for v in row["structured"] for n in v[1:]))
    else:
        print(json.dumps(data,indent=2))

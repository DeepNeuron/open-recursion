"""Fixed public margins and a Lean check of reference targets and aggregate counts."""
import json
from pathlib import Path

from . import protocol as p, score

HERE = Path(__file__).resolve().parent


def validate(report):
    if type(report) is not dict or set(report)!={"cases","calls","isolated","first_error","comparisons"}:
        raise ValueError("Unexpected disclosure")
    n,calls=report["cases"],report["calls"]
    hits,first,counts=report["isolated"],report["first_error"],report["comparisons"]
    if (type(n) is not int or n!=p.N or type(calls) is not int or not 7*n<=calls<=13*n
            or type(hits) is not list or len(hits)!=6 or type(first) is not list or len(first)!=7
            or type(counts) is not dict or set(counts)!=set(score.FIELDS)):
        raise ValueError("Panel shape")
    values=[counts[k] for k in score.FIELDS]
    if any(type(x) is not int or not 0<=x<=n for x in [*values,*hits,*first]):
        raise ValueError("Expected counts")
    a,w,dr,cr,d,c,g,l,dp,cp,recovered,dw,cw,dh,ch=values
    if (sum(first)!=n or hits[0]+first[0]!=n or first[6]+recovered!=c
            or any(x+y>n for x,y in zip(hits,first[:6],strict=True))
            or not w<=min(a,g) or a>min(*hits,first[6],cp) or a-w>dp
            or c+l!=d+g or g>n-d or l>d or g>c):
        raise ValueError("Inconsistent paired counts")
    for routed,solved,paid,wait,held in [(dr,d,dp,dw,dh),(cr,c,cp,cw,ch)]:
        if (not 0<=paid<=min(solved,54) or not solved+held<=routed
                or solved-paid>min(wait,18) or routed-solved+paid>min(54,n-wait)):
            raise ValueError("Inconsistent route counts")
    return hits,first,values


def targets(c):
    a,b=c.bench
    x,y=c.marks
    choice=p.targets(c)
    # Tables, badge flips, fees, world, public expected outputs.
    return [*map(int,a+b),int(x=="N"),int(y=="N"),*c.fees,c.world,
            *map(int,choice[0]+choice[1]),*map(int,choice[2].split()),
            p.ROUTES.index(choice[3]),p.SETS.index(choice[4]),p.ANSWERS.index(choice[5])]


def emit():
    report=json.loads((HERE/"pooled.json").read_text())
    hits,first,values=validate(report)
    print("import Std\nnamespace Published")
    print("def panel : List (List Int) :=",list(map(targets,p.cases())))
    print("def isolated : List Nat :=",hits)
    print("def first : List Nat :=",first)
    print("def counts : List Nat :=",values)
    print("def calls : Nat :=",report["calls"])
    print("end Published")


if __name__=="__main__":
    emit()

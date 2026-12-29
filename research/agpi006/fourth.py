"""Exploratory, after registration. Replace the variance meter by one K reading."""
from fractions import Fraction as Q
from itertools import combinations
import json

from . import attack, scale


def report():
    n = 256
    readings = {}
    for p in scale.PROFILES:
        for law in scale.CUMULANTS:
            k = scale.moments(p,law,n)[1]
            if attack.direct(attack.sources(p,n),law,n)[1]!=k:
                raise ValueError("microscopic moment mismatch")
            readings[p,law] = k
    def target(w):
        p,law = w
        return (law,p[1],scale.limit(p))
    margin = min(abs(readings[u]-readings[v]) for u,v in combinations(readings,2)
                 if target(u)!=target(v))
    ties = [(u,v) for u,v in combinations(readings,2) if readings[u]==readings[v]]
    return dict(n=n,worlds=len(readings),distinct_K=len(set(readings.values())),
                target_failure_radius=str(margin/2),ties=len(ties),
                witnesses=[(u,v) for u,v in combinations(readings,2)
                           if target(u)!=target(v) and abs(readings[u]-readings[v])==margin][:2],
                only_early_balanced_sign_ties=all(
                    p[0]==q[0]=="balanced" and p[1]==q[1]<8 and p[2]==-q[2] and a==b
                    for (p,a),(q,b) in ties))


if __name__=="__main__":
    print(json.dumps(report(),indent=2))

"""Exploratory. Permit any closed word per read and any signed integer weights.
Find the first possible length without imposing +/-1, two fixed arms or a pairing.
"""
from itertools import product
from math import comb
from .principle import library, moment, run, observed, score, MENU
import json


def coefficients(n):
    return [(-1)**i * comb(n-1,i) for i in range(n)]


def search(d):
    # For n=d+2 the moment nullspace has dimension one.
    w = coefficients(d+2)
    assert all(moment(w,j)==0 for j in range(d+1))
    book,_=library()
    hits=[]
    for responses in product(book,repeat=len(w)):
        f=tuple(sum(a*b for a,b in zip(w,col)) for col in zip(*responses))
        if f[1]<=0 or sum(bool(e) for e in f)!=1:
            continue
        seq=[book[t] for t in responses]
        hits.append((sum(len(t)-1 for t in seq),-f[1],seq))
    cost,k,seq=min(hits)
    return dict(degree=d,words=seq,weights=w,presses=cost,factor=-k,
                feasible=len(hits),tried=len(book)**len(w),errorAmplification=sum(map(abs,w)))


def certify(d):
    r=search(d)
    for x,v in product(range(-7,8),repeat=2):
        raw=[]
        for word in r['words']:
            y,end=run((x,v),word)
            assert end==(x,v)
            raw.append(y)
        for drift in product((-1,0,1),repeat=d+1):
            for gain in (1,2,5):
                assert score(observed(raw,gain,drift),r['weights'])==r['factor']*gain*x
    return r


if __name__=='__main__':
    print(json.dumps([certify(d) for d in MENU['degrees']],indent=2))

"""Exploratory follow-up. One ±1 error anywhere in a vector of counts."""
from .instrument import MENU, count, designs, pairs
from collections import Counter
from functools import lru_cache
import json


def orbit(n, taps):
    return min(tuple(sorted((x-s) % n for x in taps)) for s in taps)


@lru_cache(None)
def unique(n, limit):
    return [p for k in range(3,limit+1) for p in designs(n,k) if orbit(n,p) == p]


def build(a, b, limit=4):
    options = unique(len(a), limit)
    ranked = sorted(((abs(count(a,p)-count(b,p)), p) for p in options),
                    key=lambda t: (-t[0], len(t[1]), t[1]))
    gap = 0
    selected = []
    for delta, p in ranked[:3]:
        if delta:
            selected.append(p)
            gap += delta
        if gap >= 3:
            return selected
    return []


def ball(x):
    yield tuple(x)
    for i in range(len(x)):
        for sign in (-1,1):
            if x[i]+sign >= 0:
                yield tuple(u+sign if j == i else u for j,u in enumerate(x))


def audit():
    totals, witnesses = {}, {}
    for limit in (3,4):
        hist = Counter()
        for n in MENU['lengths']:
            for a,b in pairs(n):
                chosen = build(a,b,limit)
                hist[str(len(chosen))] += 1
                x,y = [[count(w,p) for p in chosen] for w in (a,b)]
                if chosen:
                    assert set(ball(x)).isdisjoint(ball(y))
                    assert not set(ball(x[:-1])).isdisjoint(ball(y[:-1]))
                if limit == 4:
                    witnesses.setdefault(str(len(chosen)),dict(a=a,b=b,taps=chosen,x=x,y=y))
        totals[str(limit)] = hist
    return dict(channels=totals, examples=witnesses)


if __name__ == '__main__':
    print(json.dumps(audit(),indent=2))

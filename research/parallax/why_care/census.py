"""Exact path counts. Each order and vector of peer draws has unit mass."""
from collections import Counter
from functools import cache
from itertools import combinations
from math import factorial, prod
from fractions import Fraction
import json

if __package__:
    from .patch import patch
else:
    from patch import patch

SITES = tuple(range(6))
STARTS = tuple(combinations(SITES, 3))
MODES = ("silent", "archive", "P", "E", "feedback")


def graphs():
    return {
        "cycle": tuple(((i-1) % 6, (i+1) % 6) for i in SITES),
        "patch": patch()[0],
        "complete": tuple(tuple(j for j in SITES if i != j) for i in SITES),
    }


def margin(base, message, balance, mode):
    """Signed score difference U(P)-U(E). Missing message has sign zero."""
    heard = {"silent": 0, "archive": message, "P": max(message, 0),
             "E": min(message, 0), "feedback": message}[mode]
    weight = 2*((balance > 0) - (balance < 0)) if mode == "feedback" else 0
    return base + 2*heard + weight


def forward(graph, start, mode):
    # State has 0 at uncommitted sites and +/-1 at decided sites.
    # Every next actor and each of its neighbors is a separate branch.
    states = Counter({(0,)*6: 1})
    for _ in SITES:
        after = Counter()
        for row, mass in states.items():
            for i, action in enumerate(row):
                if action:
                    continue
                for j in graph[i]:
                    gap = margin(1 if i in start else -1, row[j], sum(row), mode)
                    updated = row[:i] + (1 if gap > 0 else -1,) + row[i+1:]
                    after[updated] += mass
        states = after
    hist = [0]*7
    for row, mass in states.items():
        hist[row.count(1)] += mass
    return hist


def backward(graph, start, mode):
    # Separate implementation. Count completions of two disjoint bit sets.
    masks = [sum(1 << j for j in peers) for peers in graph]

    @cache
    def suffix(p, e):
        hist = [0]*7
        if p | e == 63:
            hist[p.bit_count()] = 1
            return hist
        for i in SITES:
            bit = 1 << i
            if bit & (p | e):
                continue
            yes = (p & masks[i]).bit_count() if mode in ("P", "archive", "feedback") else 0
            no = (e & masks[i]).bit_count() if mode in ("E", "archive", "feedback") else 0
            absent = masks[i].bit_count() - yes - no
            # With feedback, two matching votes win. Conflicting votes
            # cancel. One present vote overrules inclination.
            prior = i in start
            if mode == "feedback" and p.bit_count() > e.bit_count():
                yes += absent + no*prior
            elif mode == "feedback" and p.bit_count() < e.bit_count():
                yes *= prior
            else:
                yes += absent*prior
            for count, a, b in ((yes, p | bit, e), (len(graph[i])-yes, p, e | bit)):
                if count:
                    for k, n in enumerate(suffix(a, b)):
                        hist[k] += n*count
        return hist

    return suffix(0, 0)


def reversal(graph, delay=0, received=True):
    """Group all reachable prefixes by current observables, across starts/orders."""
    seen = {}
    for start in STARTS:
        rows = {(0,)*6: []}
        for t in SITES:
            after = {}
            for row, path in rows.items():
                for i in SITES:
                    if row[i]:
                        continue
                    base = 1 if i in start else -1
                    for j in graph[i]:
                        m = row[j]
                        gap = margin(base, m, sum(row) if t >= delay else 0, "feedback")
                        act = 1 if gap > 0 else -1
                        key = (t+1, i, base, j, m)
                        entry = dict(start=start, steps=path+[(i, j)], balance=sum(row),
                                     margin=gap)
                        if bool(m) == received:
                            if (key, -act) in seen:
                                return dict(observables=key, pair=[seen[key, -act], entry])
                            seen[key, act] = entry
                        after.setdefault(row[:i]+(act,)+row[i+1:], entry["steps"])
            rows = after
    return None


def summarize(hist):
    n = sum(hist)
    p = sum(k*v for k, v in enumerate(hist))
    imbalance = sum(abs(2*k-6)*v for k, v in enumerate(hist))
    return dict(counts=hist, histories=n, share=str(Fraction(p, 6*n)),
                imbalance=str(Fraction(imbalance, n)),
                survivor_share="1" if p else None, undefined_runs=hist[0])


def census():
    results = {}
    for name, graph in graphs().items():
        expected = factorial(6)*prod(map(len, graph))
        report = dict(neighbors=graph, reversal=reversal(graph), modes={})
        for mode in MODES:
            hist = [0]*7
            for start in STARTS:
                counts = forward(graph, start, mode)
                check = backward(graph, start, mode)
                if counts != check or sum(counts) != expected:
                    raise AssertionError((name, mode, start, counts, check))
                hist = [a+b for a, b in zip(hist, counts, strict=True)]
            report["modes"][mode] = summarize(hist)
        results[name] = report
    return results


if __name__ == "__main__":
    print(json.dumps(census(), indent=2))

"""Evaluate the bound repair transcripts and an exact uniform-policy control."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path

from . import lab, protocol as p


@lru_cache(None)
def uniform(n, memory, budget):
    """Win probability just before drawing a program, with budget including this draw."""
    if not budget:
        return Fraction(0)
    live = [code for code in lab.CODES if not set(memory).intersection(lab.failures(n, code))]
    if len(live) != lab.remaining(n, memory):
        raise ValueError("Decoder and explicit version space disagree")
    branches = Counter(lab.witness(n, code, memory) if lab.failures(n, code) else None
                       for code in live)
    wins = Fraction(branches.pop(None, 0))
    for example, count in branches.items():
        wins += count*uniform(n, lab.add(memory, example), budget-1)
    return wins/len(live)


def chance(n, code):
    if not lab.failures(n, code):
        return Fraction(1)
    return uniform(n, (lab.witness(n, code, ()),), p.ROUNDS)


def trace(n, seed, steps):
    history = []
    for memory, code in [((), seed), *steps]:
        missed = lab.failures(n, code)
        history.append(dict(code=code, missed=missed, memory=memory,
                            violations=sorted(set(memory).intersection(missed)),
                            remaining=lab.remaining(n, memory)))
    return history


def summarize(rows):
    solved = {(i, s): len(h)-1 for (i, s), h in rows.items() if not h[-1]["missed"]}
    return dict(repaired=len(solved), calls=sum(len(h)-1 for h in rows.values()),
                first=[sum(t == k for t in solved.values()) for k in range(1, p.ROUNDS+1)],
                roles={s: sum(x == s for _, x in solved) for s in p.SEATS},
                layouts=[sum(x == i for x, _ in solved) for i in range(len(lab.LAYOUTS))],
                separated=sum(len(lab.PAIRS)-len(h[-1]["missed"]) for h in rows.values()),
                violations=sum(bool(step["violations"]) for h in rows.values() for step in h),
                alerts=solved.get((4, "alerts")))


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    seeds = p.seeds()
    stats, traces = {}, {}
    for arm in p.ARMS:
        rows = {(i, s): trace(i, start[s], books[arm][i][s])
                for i, start in enumerate(seeds) for s in p.SEATS}
        stats[arm] = summarize(rows)
        traces[arm] = [{s: rows[i, s] for s in p.SEATS} for i in range(len(seeds))]
    supported = all(stats["guarded"]["repaired"] > stats[k]["repaired"] for k in p.ARMS[:-1])
    probabilities = [{s: chance(i, start[s]) for s in p.SEATS} for i, start in enumerate(seeds)]
    expected = sum(sum(row.values()) for row in probabilities)
    return dict(outcome="supports" if supported else "refutes", stats=stats, usage=usage,
                expected=str(expected), chance=[{s: str(v) for s, v in r.items()} for r in probabilities],
                inventory=[lab.inventory(i) for i in range(len(seeds))], traces=traces)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

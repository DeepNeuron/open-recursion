"""Freeze the first complementary pair, then open the three unfamiliar instruments."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from math import perm

from . import lab, protocol as p


def evaluate(case, proposals):
    cal = lab.panel(case, 0)
    coords = lab.fit(proposals, cal)
    fitted = len(coords) == 2
    if fitted and any(lab.predict(coords, x) != y for x, y in cal):
        raise ValueError("Inconsistent calibration lookup")
    if fitted and case == lab.SEALED:
        raise ValueError("Collapsed modes decoded")
    hits = [sum(lab.predict(coords, raw) == mode for raw, mode in lab.panel(case, phase))
            for phase in lab.PHASES[1:]]
    return dict(coords=coords, fitted=fitted, hits=hits, correct=sum(hits),
                instruments=hits.count(16), complete=sum(hits) == 48,
                contributors=len({entry[0] for entry in coords}))


def partition(form, rows):
    sig, _ = lab.profile(form, rows)
    # Complementing a bit preserves its partition.
    return sig and tuple(i for i, bit in enumerate(sig) if bit == sig[0])


def uniform(case, menus, schedule):
    """Exact probability of complete transfer under ordered sampling without replacement.

    Condition on the slots i,j and formulas a,b of the first two accepted
    partitions. Earlier draws must be invalid. Intervening draws must be
    invalid or have a's partition. These events are disjoint across i,j,a,b.
    """
    rows = lab.panel(case, 0)
    all_rows = sum((lab.panel(case, phase) for phase in lab.PHASES), ())
    parts = {e: partition(e, rows) for e in set().union(*menus.values())}
    robust = {s: [e for e in es if partition(e, all_rows)] for s, es in menus.items()}
    invalid = {s: sum(parts[e] is None for e in es) for s, es in menus.items()}
    result = Fraction()
    for i, j in combinations(range(len(schedule)), 2):
        first, second = schedule[i], schedule[j]
        for a in robust[first]:
            count = sum(parts[b] != parts[a] for b in robust[second])
            if not count:
                continue
            mass = Fraction(count)
            for seat, es in menus.items():
                before = schedule[:i].count(seat)
                between = schedule[i+1:j].count(seat)
                same = sum(parts[e] == parts[a] for e in es)
                available = invalid[seat] + same - before - int(seat == first)
                if before > invalid[seat] or between > available:
                    mass = Fraction()
                    break
                ways = perm(invalid[seat], before) * perm(available, between)
                mass *= Fraction(ways, perm(len(es), schedule[:j+1].count(seat)))
            result += mass
    return result


def summary(rows):
    cases = [rows[c] for c in lab.BANKS]
    stats = {k: sum(r[k] for r in cases) for k in ("fitted", "correct", "instruments", "complete")}
    stats["cross_role"] = sum(r["complete"] and r["contributors"] == 2 for r in cases)
    return dict(total=stats, cases=rows)


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    stages = []
    for n in range(1, p.ROUNDS + 1):
        stages.append({arm: summary({c: evaluate(c, arms[arm][:n * len(p.SEATS)])
                                     for c, arms in books.items()}) for arm in p.ARMS})
    baselines = {}
    for name, forms in (("pins", lab.FORMS[:6]), ("grammar", lab.FORMS)):
        baselines[name] = summary({c: evaluate(c, [("fixed", e) for e in forms])
                                   for c in lab.FAMILIES})
    menus = {s: p.options(s, ()) for s in p.SEATS}
    probabilities = {c: uniform(c, menus, p.SEATS * p.ROUNDS) for c in lab.FAMILIES}
    expected = sum(probabilities[c] for c in lab.BANKS)
    shared = stages[-1]["shared"]["total"]
    private = stages[-1]["private"]["total"]
    win = shared["complete"] > max(private["complete"], expected) and shared["cross_role"] > 0
    return dict(outcome="supports" if win else "refutes", usage=usage, stages=stages,
                baselines=baselines, uniform={k: str(v) for k, v in probabilities.items()},
                expected=str(expected), proposals=books)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

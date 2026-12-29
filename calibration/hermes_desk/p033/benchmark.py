"""Reconstruct every proposed policy, then evaluate all possible worlds."""
import argparse
from dataclasses import asdict
from itertools import combinations
import json
from pathlib import Path

from . import lab, panel, protocol as p


def bundle(m):
    # Simultaneous purchase. Separate every pair of different attainable answers.
    goals = lab.targets(m)
    return min(4*sum(m.prices[a] for a in subset)
               for n in range(4) for subset in combinations(range(3), n)
               if all(goals[i] == goals[j] or any(m.signals[i][a] != m.signals[j][a]
                                                  for a in subset)
                      for i, j in combinations(lab.ALL, 2)))


def controls(m):
    results = {plan: lab.evaluate(m, plan) for plan in panel.PLANS}
    winners = [plan for plan, r in results.items() if r["exact"]]
    fixed = [plan for plan, r in results.items() if r["classified"] and r["resolved"]
             and (plan == "N" or plan[2] == plan[3])]
    first, second, _ = sorted(range(3), key=m.prices.__getitem__)
    cheap = lab.coverage(m)
    if cheap != "N":
        cheap += panel.TESTS[first] + panel.TESTS[second]*2
    if not winners or not fixed:
        raise ValueError("Unattained reference")
    return dict(menu=asdict(m), targets=lab.targets(m), coverage=lab.coverage(m),
                winners=winners, minimum=lab.optimum(m), bundle=bundle(m),
                fixed=min(results[r]["paid"] for r in fixed), cheap=results[cheap]["paid"])


def summarize(rows):
    passed = {(m.domain, m.case, role) for m, role, r in rows if r["exact"]}
    complete = [r for _, _, r in rows if r["resolved"]]
    return dict(exact=len(passed), classified=sum(r["classified"] for _, _, r in rows),
                resolved=len(complete), false_blanket=len(rows)-len(complete),
                excess=sum(r["excess"] for r in complete),
                optimal_cost=sum(r["excess"] == 0 for r in complete),
                paired=sum((d, "branch", s) in passed and (d, "reprice", s) in passed
                           for d in panel.DOMAINS for s in p.SEATS),
                domain={d: sum(x == d for x, _, _ in passed) for d in panel.DOMAINS},
                case={c: sum(x == c for _, x, _ in passed) for c in panel.CASES},
                role={s: sum(x == s for _, _, x in passed) for s in p.SEATS})


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    stats = {}
    for stage, batch in books.items():
        rows = [(m, role, lab.evaluate(m, picks[role]))
                for m, picks in zip(panel.PANEL, batch, strict=True) for role in p.SEATS]
        stats[stage] = summarize(rows)
    supported = all(stats["shared"]["exact"] > stats[a]["exact"] for a in ("private", "opening"))
    return dict(outcome="supports" if supported else "refutes", usage=usage, stats=stats,
                books=books, controls=[controls(m) for m in panel.PANEL])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

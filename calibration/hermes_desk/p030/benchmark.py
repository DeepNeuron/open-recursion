"""Replay proposals, then lock policies before the eighteen transfer menus."""
import argparse
import json
from pathlib import Path

from . import lab, panel, protocol as p

PRIMARY = ("opening", *p.ARMS)


def rank(fold, rule):
    passes, _, drift = lab.feedback(fold, rule)
    return -passes, drift


def freeze(books):
    rules, teams = {}, {}
    for fold, arms in books.items():
        rules[fold], teams[fold] = {}, {}
        for arm, history in arms.items():
            for i, row in enumerate(history):
                key = ("opening", arm + "2", arm)[i]
                rules[fold][key] = row
                candidates = [(n+1, seat, h[seat]) for n, h in enumerate(history[:i+1])
                              for seat in p.SEATS]
                teams[fold][key] = min(candidates, key=lambda x: rank(fold, x[2]))
        teams[fold]["grammar"] = min(lab.RULES, key=lambda rule: rank(fold, rule))
    return rules, teams


def summarize(pairs):
    rows = [(k, c, lab.trial(k, c, r)) for k, r in pairs for c in panel.KINDS]
    counts = {status: sum(x == status for _, _, x in rows)
              for status in ("solved", "blocked", "miss", "drift")}
    counts["passed"] = counts["solved"] + counts["blocked"]
    counts["kinds"] = {c: sum(x in lab.SUCCESS for _, kind, x in rows if kind == c)
                       for c in panel.KINDS}
    return counts


def rigs(fold):
    return [k for k in panel.HELD if panel.prior.RIGS[k][0] == fold]


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    rules, teams = freeze(books)
    stats = {}
    for stage in rules[panel.INDUSTRIES[0]]:
        scores = {(f, s): summarize((k, rules[f][stage][s]) for k in rigs(f))["passed"]
                  for f in panel.INDUSTRIES for s in p.SEATS}
        summary = summarize((k, rules[f][stage][s]) for f, s in scores for k in rigs(f))
        summary["complete"] = sum(v == 6 for v in scores.values())
        summary["by_fold"] = {f: {s: scores[f, s] for s in p.SEATS} for f in panel.INDUSTRIES}
        summary["team"] = summarize((k, teams[f][stage][2]) for f in panel.INDUSTRIES
                                    for k in rigs(f))
        stats[stage] = summary
    support = all(stats["shared"]["complete"] > stats[a]["complete"]
                  for a in ("opening", "private", "aggregate"))
    catalog = {r: summarize((k, r) for k in panel.HELD) for r in lab.RULES}
    winners = [r for r in catalog if catalog[r]["passed"] == 18]
    hits = [(stage, f, s, r) for f, by_stage in rules.items() for stage, row in by_stage.items()
            for s, r in row.items() if r in winners]
    control = summarize((k, teams[f]["grammar"]) for f in panel.INDUSTRIES for k in rigs(f))
    cases = {}
    for k in panel.HELD:
        for c in panel.KINDS:
            group, fixed = lab.oracle(k, c)
            best, bank = panel.bank(k, c)
            cases[f"{k}_{c}"] = dict(minima=best, group=group, fixed=fixed, vectors=sorted(bank),
                                     trials={r: lab.trial(k, c, r) for r in lab.RULES})
    return dict(outcome="supports" if support else "refutes", usage=usage, stats=stats,
                rules=rules, teams=teams, catalog=catalog, winners=winners, hits=hits,
                practice_winner=control, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

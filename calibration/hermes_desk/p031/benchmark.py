"""Replay the bound proposals before computing any transfer score."""
import argparse
import json
from pathlib import Path

from . import lab, panel, protocol as p

PRIMARY = ("opening", *p.ARMS)


def rank(fold, rule):
    passes, premature, _, _ = lab.feedback(fold, rule)
    return -passes, premature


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


def rigs(fold):
    return tuple(k for k in panel.HELD if panel.layouts.prior.RIGS[k][0] == fold)


def summarize(pairs):
    from collections import Counter

    counts = Counter(lab.grade(k, v, rule) for k, rule in pairs for v in panel.VARIANTS)
    return {name: counts[name] for name in ("pass", "premature", "gate", "allocation")}


def record(result):
    return dict(status=result.status, units=result.units,
                low=None if result.low is None else str(result.low),
                high=None if result.high is None else str(result.high))


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    rules, teams = freeze(books)
    stats = {}
    n = len(panel.VARIANTS) * 2
    for stage in rules[panel.INDUSTRIES[0]]:
        picks = {(f, s): rules[f][stage][s] for f in panel.INDUSTRIES for s in p.SEATS}
        summary = summarize((k, r) for (f, _), r in picks.items() for k in rigs(f))
        counts = {f: {s: summarize((k, picks[f, s]) for k in rigs(f))["pass"] for s in p.SEATS}
                  for f in panel.INDUSTRIES}
        summary["complete"] = sum(score == n for row in counts.values() for score in row.values())
        summary["by_fold"] = counts
        summary["profiles"] = {
            v: sum(lab.grade(k, v, r) == "pass" for (f, _), r in picks.items() for k in rigs(f))
            for v in panel.VARIANTS}
        summary["team"] = summarize((k, teams[f][stage][2]) for f in panel.INDUSTRIES
                                    for k in rigs(f))
        stats[stage] = summary
    support = all(stats["shared"]["pass"] > stats[a]["pass"]
                  for a in ("opening", "private", "aggregate"))
    catalog = {r: summarize((k, r) for k in panel.HELD) for r in lab.RULES}
    winners = [r for r, result in catalog.items()
               if result["pass"] == len(panel.HELD)*len(panel.VARIANTS)]
    hits = [(stage, f, s, r) for f, by_stage in rules.items() for stage, row in by_stage.items()
            for s, r in row.items() if r in winners]
    control = summarize((k, teams[f]["grammar"]) for f in panel.INDUSTRIES for k in rigs(f))
    cases = {k: dict(endpoints=panel.endpoints(k),
                     reference={v: record(lab.reference(panel.case(k, v))) for v in panel.VARIANTS})
             for k in panel.HELD}
    return dict(outcome="supports" if support else "refutes", usage=usage, stats=stats,
                rules=rules, teams=teams, catalog=catalog, winners=winners, hits=hits,
                practice_winner=control, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

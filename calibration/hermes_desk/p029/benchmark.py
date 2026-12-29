"""Replay proposals, then lock policies before the twelve transfer menus."""
import argparse
import json
from pathlib import Path

from . import lab, protocol as p

PRIMARY = ("opening", *p.ARMS)


def rank(fold, rule):
    passes, efficient = lab.feedback(fold, rule)
    return -passes, -efficient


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
    rows = [(k, c, lab.trial(k, c, r)) for k, r in pairs for c in lab.TARIFFS]
    result = {field: sum(row[field] for _, _, row in rows)
              for field in ("passed", "efficient", "anonymous", "stable", "same_tree")}
    result["max_drift"] = max(row["drift"] for _, _, row in rows)
    result["tariffs"] = {c: sum(row["passed"] for _, t, row in rows if t == c)
                         for c in lab.TARIFFS}
    return result


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    rules, teams = freeze(books)
    stats = {}
    for stage in rules[lab.INDUSTRIES[0]]:
        picks = [(k, s, rules[lab.RIGS[k][0]][stage][s]) for k in lab.HELD for s in p.SEATS]
        summary = summarize((k, r) for k, _, r in picks)
        summary["roles"] = {s: summarize((k, r) for k, t, r in picks if t == s)["passed"]
                            for s in p.SEATS}
        summary["industries"] = {
            f: summarize((k, r) for k, _, r in picks if lab.RIGS[k][0] == f)["passed"]
            for f in lab.INDUSTRIES}
        summary["team"] = summarize((k, teams[lab.RIGS[k][0]][stage][2]) for k in lab.HELD)
        stats[stage] = summary
    support = all(stats["shared"]["passed"] > stats[k]["passed"]
                  for k in ("opening", "private", "anonymous"))
    catalog = {r: summarize((k, r) for k in lab.HELD) for r in lab.RULES}
    practice_winner = summarize((k, teams[lab.RIGS[k][0]]["grammar"]) for k in lab.HELD)
    cases = {f"{k}_{c}": dict(minima=lab.catalogue(k, c)[2],
                              trials={r: lab.trial(k, c, r) for r in lab.RULES})
             for k in lab.HELD for c in lab.TARIFFS}
    return dict(outcome="supports" if support else "refutes", usage=usage, stats=stats,
                catalog=catalog, practice_winner=practice_winner, rules=rules,
                teams=teams, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

"""Replay proposals, then lock policies before the six transfer triples."""
import argparse
import json
from pathlib import Path

from . import lab, protocol as p

PRIMARY = ("opening", *p.ARMS)


def rank(fold, rule):
    passes, stable, price, wire, excess = lab.feedback(fold, rule)
    return -passes, -stable, -price-wire, excess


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


def check_witness(rig, condition, rule):
    result = lab.trial(rig, condition, rule)
    if result["swap"]:
        a, b = map(lab.LETTERS.index, result["swap"])
        rows = list(range(7))
        rows[a], rows[b] = rows[b], rows[a]
        changed = lab.menu(rig, condition, rows)
        alt = lab.compiler(changed)(rule)[0]
        before = lab.physical(lab.menu(rig, condition), result["policy"])
        if lab.physical(changed, alt) == before:
            raise ValueError("Failed tie witness")
    return result


def summarize(pairs):
    counts = dict(pass_all=0, stable=0, price=0, wire=0, excess=0, optimal=0)
    for rig, rule in pairs:
        row = lab.grade(rig, rule)
        for k in counts:
            counts[k] += row[k]
    return counts


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    rules, teams = freeze(books)
    stages = list(rules[lab.INDUSTRIES[0]])
    stats = {}
    for stage in stages:
        choices = {(rig, r): rules[lab.RIGS[rig][0]][stage][r]
                   for rig in lab.HELD for r in p.SEATS}
        summary = summarize((rig, rule) for (rig, r), rule in choices.items())
        summary["roles"] = {r: sum(lab.grade(k, choices[k, r])["pass_all"] for k in lab.HELD)
                            for r in p.SEATS}
        summary["industries"] = {
            f: sum(lab.grade(k, rule)["pass_all"] for (k, _), rule in choices.items()
                   if lab.RIGS[k][0] == f) for f in lab.INDUSTRIES}
        summary["team"] = summarize((k, teams[lab.RIGS[k][0]][stage][2]) for k in lab.HELD)
        stats[stage] = summary
    outcome = ("supports" if all(stats["shared"]["pass_all"] > stats[k]["pass_all"]
                                 for k in ("opening", "private", "scrambled")) else "refutes")
    catalog = {r: summarize((k, r) for k in lab.HELD) for r in lab.RULES}
    practice_winner = summarize((k, teams[lab.RIGS[k][0]]["grammar"]) for k in lab.HELD)
    cases = {}
    for rig in lab.HELD:
        fold = lab.RIGS[rig][0]
        roots = [lab.optimum(rig, c)[2] for c in lab.CONDITIONS]
        if len(set(roots)) != 3:
            raise ValueError("Missing switch")
        for condition in lab.CONDITIONS:
            best, policy, root, _ = lab.optimum(rig, condition)
            cases[f"{rig}_{condition}"] = dict(
                rig=rig, fold=fold, condition=condition, minimum=best, root=root, oracle=policy,
                trials={r: check_witness(rig, condition, r) for r in lab.RULES})
    return dict(outcome=outcome, usage=usage, stats=stats, catalog=catalog,
                practice_winner=practice_winner, rules=rules, teams=teams, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

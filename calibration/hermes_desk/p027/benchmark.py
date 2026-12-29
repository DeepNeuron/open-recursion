"""Read the complete transcript before evaluating any transfer case."""
import argparse
import json
from pathlib import Path

from ..p026 import benchmark as base
from . import lab, protocol as p

PRIMARY = ("opening", *p.ARMS)


def selections(books):
    """Compile individual rounds and practice-only team choices without test data."""
    rounds, teams, full = {}, {}, {}
    for fold, histories in books.items():
        def training(rule):
            return sum(lab.feedback(fold, rule))

        rounds[fold] = {"opening": histories["shared"][0]}
        teams[fold] = {}
        for arm, history in histories.items():
            for i, row in enumerate(history):
                stage = "opening" if not i else (arm if i == p.ROUNDS - 1 else arm + str(i + 1))
                rounds[fold][stage] = row
                proposed = [(n + 1, seat, h[seat]) for n, h in enumerate(history[:i+1])
                            for seat in p.SEATS]
                teams[fold][stage] = min(proposed, key=lambda item: training(item[2]))
        full[fold] = min(lab.RULES, key=training)
    return rounds, teams, full


def evaluate(menus, rounds, teams, full):
    cases = {}
    for name, menu in menus.items():
        rig, rate, view = name.split("_")
        fold = lab.RIGS[rig][0]
        rules = sorted({r for row in rounds[fold].values() for r in row.values()} | {full[fold]})
        trees = {r: lab.policy(menu, r) for r in rules}
        best, oracle, roots, _ = base.solve(menu)
        trees.update(cheapest=base.greedy(menu), balanced=base.greedy(menu, True), oracle=oracle)
        paths = {k: lab.costs(menu, t) for k, t in trees.items()}
        worst = {k: max(row) for k, row in paths.items()}
        if worst["oracle"] != best or min(worst.values()) < best:
            raise ValueError("Failed optimality check")
        cases[name] = dict(fold=fold, rig=rig, rate=rate, view=view, menu=menu,
                           trees=trees, paths=paths, worst=worst, roots=roots,
                           physical={k: menu[t[0]][2] for k, t in trees.items()},
                           team={s: worst[item[2]] for s, item in teams[fold].items()})
    return cases


def tally(stage, cases, rounds):
    domains = dict.fromkeys(lab.INDUSTRIES, 0)
    views = dict.fromkeys(lab.VIEWS, 0)
    by_role = dict.fromkeys(p.SEATS, 0)
    optimum = regret = label_root = price_root = label_cost = 0
    for case in cases.values():
        rig, fold, view, rate = (case[k] for k in ("rig", "fold", "view", "rate"))
        for seat, rule in rounds[fold][stage].items():
            price = case["worst"][rule]
            domains[fold] += price
            views[view] += price
            by_role[seat] += price
            optimum += int(price == case["worst"]["oracle"])
            regret += price - case["worst"]["oracle"]
            if view == "plain":
                other = cases[f"{rig}_{rate}_shuffle"]
                label_root += int(case["physical"][rule] != other["physical"][rule])
                label_cost += int(price != other["worst"][rule])
            if rate == "a":
                other = cases[f"{rig}_b_{view}"]
                price_root += int(case["physical"][rule] != other["physical"][rule])
    train = sum(sum(lab.feedback(f, r)) for f, stages in rounds.items()
                for r in stages[stage].values())
    return dict(total=sum(domains.values()), practice=train, industries=domains, views=views,
                roles=by_role, optimal=optimum, regret=regret, label_root=label_root,
                price_root=price_root, label_cost=label_cost,
                team=sum(c["team"][stage] for c in cases.values()))


def verdict(stats):
    shared, private = stats["shared"], stats["private"]
    wins = all(shared["total"] < stats[s]["total"] for s in ("opening", "private", "scrambled"))
    robust = all(v < private[group][k] for group in ("industries", "views")
                 for k, v in shared[group].items())
    return "supports" if wins and robust else "refutes"


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    rounds, teams, full = selections(books)
    cases = evaluate(lab.transfer(), rounds, teams, full)
    stats = {s: tally(s, cases, rounds) for s in rounds[lab.INDUSTRIES[0]]}
    controls = {k: sum(c["worst"][k] for c in cases.values())
                for k in ("cheapest", "balanced", "oracle")}
    controls["grammar"] = sum(c["worst"][full[c["fold"]]] for c in cases.values())
    return dict(outcome=verdict(stats), usage=usage, stats=stats, controls=controls,
                rules=rounds, teams=teams, full=full, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

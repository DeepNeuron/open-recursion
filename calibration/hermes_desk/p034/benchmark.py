"""Replay the sealed transcripts and evaluate separation on all controller partitions."""
import argparse
import json
from pathlib import Path

from . import lab, panel, protocol as p

BLIND = panel.CASES["blind"][0]


def measure(layout, code):
    missing = lab.missed(layout, code, panel.WORLDS)
    return dict(universal=not missing, practice=not lab.missed(layout, code, panel.PRACTICE),
                blind=not lab.missed(layout, code, BLIND),
                separated=len(lab.conflicts(panel.WORLDS))-len(missing),
                resolved=sum(v != "?" for v in lab.outcomes(layout, code).values()))


def baseline():
    # Each permutation is a bijection on the program grammar.
    layout = panel.LAYOUTS[0]
    results = {code: measure(layout, code) for code in lab.PROGRAMS}
    fixed = [r for code, r in results.items() if code[:3] == code[3:]]
    winners = [code for code, r in results.items() if r["universal"]]
    return dict(old=measure(layout, "X11X11"), winners=winners,
                practice=sum(r["practice"] for r in results.values()),
                fixed=sum(r["universal"] for r in fixed),
                fixed_best=max(r["resolved"] for r in fixed),
                blind=sum(r["blind"] for r in results.values()))


def score(path=p.HERE / "calls.jsonl"):
    books, usage = p.replay(path)
    stats, teams = {}, {}
    for stage, batch in books.items():
        team = [lab.combine(layout, [row[s] for s in p.SEATS])
                for layout, row in zip(panel.LAYOUTS, batch, strict=True)]
        teams[stage] = team
        rows = {(i, s): measure(layout, batch[i][s])
                for i, layout in enumerate(panel.LAYOUTS) for s in p.SEATS}
        totals = {key: sum(r[key] for r in rows.values()) for key in rows[0, p.SEATS[0]]}
        stats[stage] = dict(**totals,
            roles={s: sum(rows[i, s]["universal"] for i in range(len(batch))) for s in p.SEATS},
            layouts=[sum(rows[i, s]["universal"] for s in p.SEATS) for i in range(len(batch))],
            changed=sum(batch[i][s] != books["opening"][i][s] for i, s in rows),
            team=sum(measure(layout, code)["universal"]
                     for layout, code in zip(panel.LAYOUTS, team, strict=True)),
            hits=[(i, s, batch[i][s]) for (i, s), r in rows.items() if r["universal"]])
    support = all(stats["shared"]["universal"] > stats[a]["universal"] for a in p.STAGES[:-1])
    return dict(outcome="supports" if support else "refutes", usage=usage,
                baseline=baseline(), stats=stats, books=books, teams=teams)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

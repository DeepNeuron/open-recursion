"""Build the standalone PARALLAX-018 replay with no model or network at viewing time."""
import argparse
import json
from pathlib import Path

from .benchmark import CELLS, HERE, desk, display, replay, report, variant, views
from .diagnostics import diagnostics


def requests(cases, probes):
    """Show just the open requests. Preserve the original order of the two options."""
    out = []
    by_case = {tape[0]: tape for tape in desk.CASES}
    for case, owner, flip, before, peers in views(cases, probes):
        if not peers:
            continue
        venue = case["venue"]
        domain = desk.domain_for(venue)
        notes, key, gain, _ = desk.packet(by_case[case["case"]], venue)
        after = desk.state(case["known"], venue, True, case["hit"])
        replies = case["replies"]
        records = {}
        for cell in CELLS:
            messages, _ = variant(owner, domain, 4, notes, key, display(cell, flip))
            first, second = messages[1]["content"].splitlines()[1:3]
            records[cell] = [first.removeprefix("FIRST: "), second.removeprefix("SECOND: ")]
        out.append(dict(case=case["case"], venue=venue, domain=domain, owner=owner, flip=flip,
                        own=replies[owner][display("000", flip)], before=before, after=after,
                        key=case["key"], gain=gain, peers=peers, records=records,
                        positives=sum(case["known"].values()), known=len(case["known"]),
                        answers={s: {c: row[display(c, flip)] for c in CELLS}
                                 for s, row in replies.items() if s != owner}))
    return out


def build(data):
    payload = dict(requests={p: requests(cases, data["probes"]) for p, cases in data["panels"].items()},
                   scores={str(t): report(data, t) for t in (60, 40)},
                   offers={s: desk.OFFERS[s] for s in desk.SEATS}, cells=CELLS,
                   checks=diagnostics(data), usage=data["usage"])
    stars = (HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    html = build(replay())
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(html)

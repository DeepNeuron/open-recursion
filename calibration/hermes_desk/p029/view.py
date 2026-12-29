"""Build a portable comparison of two displays at maximum per-case drift."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, lab, protocol as p


def example(k, c, rule):
    bills = lab.catalogue(k, c)[0]
    counts, views = lab.resolve(k, lab.candidates(k, c, rule))
    paths = lab.library(k)[1]
    # Pick two displays attaining the largest change, preferring different
    # trees even when all bills are constant.
    first, last = next(iter(counts)), next(reversed(counts))
    gap = 0
    for j in lab.CASES:
        a = min(counts, key=lambda i: bills[i][j])
        d = max(counts, key=lambda i: bills[i][j])
        if bills[d][j] - bills[a][j] > gap:
            first, last = a, d
            gap = bills[d][j] - bills[a][j]

    def show(i, reverse=False):
        order, cols = views[i]
        rows = lab.ORDERS[order]
        if reverse:
            rows, cols = rows[::-1], cols[::-1]
        return dict(rows="".join(lab.LETTERS[x] for x in rows), cols=cols,
                    paths=["".join(lab.LETTERS[x] for x in path) for path in paths[i]],
                    costs=bills[i])

    return [show(first), show(last, first == last)]


def build():
    report = b.score()
    data = dict(rigs={k: lab.RIGS[k] for k in lab.HELD}, rules=report["rules"],
                teams=report["teams"], keys=lab.RULES, seats=p.SEATS, menus={},
                stats={a: report["stats"][a] for a in b.PRIMARY})
    for k in lab.HELD:
        for c in lab.TARIFFS:
            name = f"{k}_{c}"
            data["menus"][name] = dict(**report["cases"][name],
                fees=[row[0] for row in lab.menu(k, c).values()],
                views={r: example(k, c, r) for r in lab.RULES})
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())

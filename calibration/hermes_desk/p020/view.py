"""Standalone discovery exercise and inspection of all agent proposals."""
import argparse
import json
from pathlib import Path

from . import benchmark as b
from . import laws as lab
from .diagnostics import suggest


def payload(result):
    # Browser input is looked up in this finite dictionary, never evaluated.
    ids, formulas = {}, {}
    for text, vector in lab.catalogue().items():
        if vector not in ids:
            ids[vector] = len(ids)
        formulas[text] = ids[vector]
    panels = {}
    for p in lab.PANELS:
        panels[p] = {}
        for w in lab.WORLDS:
            fitted = lab.matches(w, p)
            names = {}
            for expr, vector in lab.catalogue().items():
                if vector in fitted:
                    if vector not in names or len(expr) < len(names[vector]):
                        names[vector] = expr
            panels[p][w] = dict(rows=lab.observations(w, p), fits=sorted(names.values()),
                                suggestion=suggest(w, p),
                                target=ids[next(iter(fitted))] if len(fitted) == 1 else None)
    return dict(result=result, panels=panels, functions=list(ids), formulas=formulas,
                grid=lab.GRID, held=lab.TEST, drive=[lab.drive(i) for i in range(27)])


def build(result):
    stars = (b.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    template = (b.HERE / "viewer.html").read_text()
    return template.replace("/* STARS */", stars).replace("/* DATA */null",
        json.dumps(payload(result), separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build(b.score())
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(page)

"""Package the replay and compressed all-display program outputs for offline use."""
import argparse
import json
from pathlib import Path

from . import benchmark as b, lab, panel, protocol as p


def build():
    report = b.score()
    data = dict(rules=report["rules"], seats=p.SEATS, menus={}, catalog=report["catalog"],
                stats={a: report["stats"][a] for a in b.PRIMARY})
    for k in panel.HELD:
        for c in panel.KINDS:
            name = f"{k}_{c}"
            case = report["cases"][name]
            vectors = case["vectors"]
            choices = {r: sorted({vectors.index(v) for v in lab.outputs(k, c, r).values()
                                  if v is not None}) for r in lab.RULES}
            fold, labels, _ = panel.prior.RIGS[k]
            data["menus"][name] = dict(**case, fold=fold, labels=labels.split("|"),
                                        checks=[v[:2] for v in panel.menu(k, c).values()],
                                        choices=choices)
    stars = (p.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return (p.HERE / "viewer.html").read_text().replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    with parser.parse_args().output.open("x") as stream:
        stream.write(build())

"""Make an offline audit page for the two separately registered experiments."""
import argparse
import json
from pathlib import Path

from .benchmark import HERE, MODELS, NOTES, PROBES, RULES, SEATS, render, replay, schedule
from .forced import evaluate
from .sensitivity import inspect


def build():
    path = HERE / "run.jsonl"
    primary = replay(path)
    data = dict(scores=primary["panels"], diagnostic=evaluate(), sensitivity=inspect(), models=dict(zip(SEATS, MODELS)),
                blocks=[], receipts={})
    for (_, kind, item), line in zip(schedule(), path.read_text().splitlines(), strict=True):
        row = json.loads(line)
        if kind == "probe":
            details = {task: {} for task in RULES}
            records = iter(row["answers"])
            for task in RULES:
                for seat in SEATS:
                    details[task][seat] = [
                        [note, key, next(records)["choices"]] for note, key in PROBES[row["block"]][task]]
            data["blocks"].append(dict(profiles=row["profiles"], probes=details, cases=[]))
        else:
            feeds, _ = render(item, kind)
            if kind == "original":
                data["blocks"][-1]["cases"].append(item[0])
            data["receipts"][kind+"_"+item[0]] = dict(routes=row["routes"],
                                                       notes=[NOTES[f.receipt] for f in feeds])
    stars = HERE.parents[2] / "playground/parallax/stars.js"
    return (HERE / "viewer.html").read_text().replace(
        "/* STARS */", stars.read_text()).replace("/* DATA */null", json.dumps(data).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build()
    with args.output.open("x", encoding="utf-8") as out:
        out.write(page)

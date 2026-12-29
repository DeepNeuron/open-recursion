"""Generate a local, self-contained replay. All decisions are scored in Python."""
import argparse
import json
from pathlib import Path

from .benchmark import CASES, HERE, NOTES, judgment, render, replay


def build(path):
    data = replay(path)
    packets = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        packets[row["condition"], row["case"]] = row["agents"]
    for panel, rows in data["cases"].items():
        condition, visibility = panel.split("_")
        for case, entry in zip(CASES, rows, strict=True):
            feeds, routes = render(case, condition)
            entry.update(tape=case[2], reports=[])
            for i, (feed, agent) in enumerate(zip(feeds, packets[condition, case[0]], strict=True)):
                entry["reports"].append(dict(
                    seat=agent["seat"], model=agent["model"], answers=agent["answers"],
                    verdict=judgment(agent["answers"]), note=NOTES[feed.receipt],
                    gain=feed.closing - feed.opening, receipt=feed.receipt,
                    origin=routes[i].upper() if visibility == "disclosed" else f"Port {i+1}"))
    stars = HERE.parents[2] / "playground/parallax/stars.js"
    return (HERE / "viewer.html").read_text().replace(
        "/* STARS */", stars.read_text()).replace("/* DATA */null", json.dumps(data).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--votes", type=Path, default=HERE / "votes.jsonl")
    args = parser.parse_args()
    page = build(args.votes)
    with args.output.open("x", encoding="utf-8") as out:
        out.write(page)

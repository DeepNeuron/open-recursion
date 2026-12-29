"""Build the offline exchange from validated model answers and the published scenario."""
import argparse
import json
from pathlib import Path

from .benchmark import HERE, LIVE, replay


def build():
    data = replay()
    data["notes"] = LIVE
    template = (HERE / "viewer.html").read_text()
    stars = (HERE.parents[2] / "playground/parallax/stars.js").read_text()
    return template.replace("/* STARS */", stars).replace(
        "/* DESK */null", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build()
    with args.output.open("x", encoding="utf-8") as out:
        out.write(page)

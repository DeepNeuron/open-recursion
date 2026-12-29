"""PRE-0010. Isolated vote sensitivity check, separate from the six-voter benchmark."""
import argparse
import json
import os
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from .benchmark import HERE, MODELS, SEATS, VOTES, digest, prompts
from .collect import Agent, WEIGHTS, inference

GAINS = (100, 250, 299, 300, 350, 500)


def trials():
    for seat, model in zip(SEATS, MODELS):
        # Fix each agent's tool to its observed choice in RES-0006.
        tool = "PERCENT" if model == "qwen" else "BPS"
        for gain in GAINS:
            for arm in ("original", "examples"):
                messages = prompts(seat, gain, tool)
                if arm == "examples":
                    low, high = (("2.00%", "4.00%") if tool == "PERCENT"
                                 else ("200 basis points", "400 basis points"))
                    messages[-1]["content"] = (
                        f"Examples: a gain of {low} means WAIT. A gain of {high} means BUY. "
                        + messages[-1]["content"])
                yield dict(seat=seat, model=model, gain=gain, arm=arm,
                           input=digest(json.dumps(messages, sort_keys=True).encode())), messages


def score(path):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    summary = {}
    for (expected, _), row in zip(trials(), rows, strict=True):
        if row.get("vote") not in VOTES or row != dict(expected, vote=row["vote"]):
            raise ValueError("Invalid diagnostic row")
        part = summary.setdefault(row["arm"], {})
        cells = part.setdefault(row["seat"], dict(correct=0, votes=""))
        cells["correct"] += (row["vote"] == "BUY") == (row["gain"] >= 300)
        cells["votes"] += row["vote"][0]
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", nargs=3, type=Path, metavar=("SERVER", "WEIGHTS", "OUTPUT"))
    args = parser.parse_args()
    path = HERE / "probe.jsonl"
    if args.collect:
        binary, folder, path = args.collect
        if version("hermes-agent") != "0.19.0":
            raise ValueError("Use hermes-agent[mcp]==0.19.0")
        with TemporaryDirectory() as tmp, ExitStack() as stack:
            os.environ["HERMES_HOME"] = tmp
            urls = {m: stack.enter_context(inference(binary, folder, m, port))
                    for port, m in enumerate(WEIGHTS, 17301)}
            with path.open("x") as out:
                for trial, messages in trials():
                    seat, model = trial["seat"], trial["model"]
                    vote, _ = Agent(seat, model, urls[model]).choose(messages, VOTES)
                    print(json.dumps(dict(trial, vote=vote)), file=out, flush=True)
    print(json.dumps(score(path), indent=2))


if __name__ == "__main__":
    main()

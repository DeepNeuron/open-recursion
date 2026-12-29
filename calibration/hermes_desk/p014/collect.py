"""Collect PARALLAX-014 judgments and paired Live Council audits on loopback."""
import argparse
import json
import os
import tempfile
import time
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path

from ..collect import Agent, WEIGHTS, council, inference
from .benchmark import (CASES, MODELS, PORTS, SEATS, binding, evidence,
                        judgment, prompts, render, replay)


def act(agent, feed):
    start = time.monotonic()
    answers = ""
    inputs = outputs = 0
    for messages in prompts(agent.seat, feed.receipt):
        answer, usage = agent.choose(messages, ("A", "B"))
        answers += answer
        inputs += usage.prompt_tokens
        outputs += usage.completion_tokens
    return dict(seat=agent.seat, model=agent.model, input=binding(agent.seat, feed),
                answers=answers, in_tokens=inputs, out_tokens=outputs,
                ms=round(1000 * (time.monotonic() - start)))


def collect(agents, submit, trace, out):
    for condition in ("original", "faults"):
        for case in CASES:
            feeds, routes = render(case, condition)
            answers = [act(a, f) for a, f in zip(agents, feeds)]
            row = dict(case=case[0], condition=condition, agents=answers)
            for visibility, graph in (("disclosed", routes), ("masked", PORTS)):
                challenge = submit("desk", type="challenge", role="Audit",
                                   text=f"{case[0]} {condition} {visibility}")
                parents = []
                for i, feed in enumerate(feeds):
                    verdict = judgment(answers[i]["answers"])
                    record = evidence(i, feed, verdict, graph, parents)
                    parents.append(submit(SEATS[i], target=challenge, **record))
                row[visibility] = trace(challenge)
                if row[visibility] != graph:
                    raise ValueError("Source trace mismatch")
            print(json.dumps(row, separators=(",", ":")), file=out, flush=True)
            print(f"Recorded {condition} {case[0]}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        urls = {m: stack.enter_context(inference(args.server, args.weights, m, port))
                for port, m in enumerate(WEIGHTS, 17301)}
        agents = [Agent(s, m, urls[m]) for s, m in zip(SEATS, MODELS)]
        submit, trace = stack.enter_context(council(Path(tmp)))
        with args.output.open("x", encoding="utf-8") as out:
            collect(agents, submit, trace, out)
    print(json.dumps(replay(args.output), indent=2))


if __name__ == "__main__":
    main()

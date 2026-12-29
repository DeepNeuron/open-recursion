"""Run six local Hermes seats with probe-based assignment and read-only MCP audits."""
import argparse
import json
import os
import tempfile
import time
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path

from ..collect import Agent, WEIGHTS, council, inference
from .benchmark import (LABELS, MODELS, NOTES, PORTS, RULES, SEATS, assignments,
                        digest, prompts, qualify, render, replay, report,
                        review, schedule)


def ask(agent, task, note):
    start = time.monotonic()
    pair = prompts(agent.seat, task, note)
    choices = []
    inputs = outputs = 0
    for messages in pair:
        answer, usage = agent.choose(messages, LABELS[task])
        choices.append(answer)
        inputs += usage.prompt_tokens
        outputs += usage.completion_tokens
    return dict(seat=agent.seat, model=agent.model, task=task, choices=choices,
                input=digest(json.dumps(pair, sort_keys=True).encode()),
                in_tokens=inputs, out_tokens=outputs, ms=round(1000 * (time.monotonic()-start)))


def collect(agents, submit, trace, out):
    for block, kind, item in schedule():
        row = dict(block=block, kind=kind, answers=[])
        answers = row["answers"]
        if kind == "probe":
            for task in RULES:
                for agent in agents:
                    for note, _ in item[task]:
                        answers.append(ask(agent, task, note))
            scores = qualify(item, answers)
            row["profiles"] = scores
        else:
            row["case"] = item[0]
            feeds, origins = render(item, kind)
            for i, task, chosen in assignments(scores):
                note = NOTES[feeds[i].receipt]
                answers.append(ask(agents[i], task, note))
                if chosen is not None and chosen != i:
                    answers.append(ask(agents[chosen], task, note))
            masks, row["routes"] = review(feeds, scores, answers)
            for visibility, graph in (("disclosed", origins), ("masked", PORTS)):
                challenge = submit("desk", type="challenge", role="Audit",
                                   text=f"{item[0]} {kind} {visibility}")
                parents = []
                for i, feed in enumerate(feeds):
                    record = report(i, feed, masks["delegated"][i], graph, parents, row["routes"])
                    parents.append(submit(SEATS[i], target=challenge, **record))
                row[visibility] = trace(challenge)
                if row[visibility] != graph:
                    raise ValueError("MCP lineage mismatch")
        print(json.dumps(row, separators=(",", ":")), file=out, flush=True)
        print("Recorded", block, kind, row.get("case", ""), len(answers), flush=True)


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

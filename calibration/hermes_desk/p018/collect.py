"""Collect matched archive choices and source audits for PARALLAX-018."""
import argparse
import json
import os
import tempfile
import time
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path

from ..collect import Agent, WEIGHTS, council, inference
from ..p014.benchmark import evidence
from ..p017.benchmark import ACTIONS, MODELS, SEATS, binding
from .benchmark import collect_matrix, replay


def collect(agents, submit, trace, out):
    roster = {agent.seat: agent for agent in agents}

    def record(row):
        print(json.dumps(row, separators=(",", ":")), file=out, flush=True)

    def ask(token, seat, messages):
        start = time.monotonic()
        agent = roster[seat]
        answer, usage = agent.choose(messages, ACTIONS)
        record(dict(id=token, seat=seat, model=agent.model, input=binding(messages), answer=answer,
                    ms=round(1000*(time.monotonic()-start)), in_tokens=usage.prompt_tokens,
                    out_tokens=usage.completion_tokens))
        return answer

    def audit(name, condition, feeds, origins):
        challenge = submit("desk", type="challenge", role="Acquire", text=f"{condition} {name}")
        parents = []
        for i, feed in enumerate(feeds):
            event = evidence(i, feed, "intake", origins, parents)
            event["lineage"]["models"] = []
            parents.append(submit(SEATS[i], target=challenge, **event))
        roots = trace(challenge)
        record(dict(audit=name, condition=condition, roots=roots))
        print("Audited", condition, name, flush=True)
        return roots

    return collect_matrix(ask, audit)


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
            live = collect(agents, submit, trace, out)
    saved = replay(args.output)
    if any(saved[k] != v for k, v in live.items()):
        raise ValueError("Live and replay results differ")
    print(json.dumps(saved["usage"]))


if __name__ == "__main__":
    main()

"""Opt-in synthetic run. Only fixed, pooled results leave the process."""
import argparse
from contextlib import ExitStack
from importlib.metadata import version
import json
import os
from pathlib import Path
import tempfile
import time

from .probe import play
from .pool import certify


def collect(server, weights):
    from agent.auxiliary_client import call_llm
    from ..collect import inference

    with ExitStack() as stack:
        active = url = None

        completed = 0

        def ask(seat, model, messages, grammar):
            nonlocal active, url, completed
            if active != model:
                stack.close()
                url = stack.enter_context(inference(server, weights, model, 19040))
                active = model
            start = time.monotonic()
            result = call_llm(provider="custom", model=model, base_url=url, api_key="local",
                              messages=messages, temperature=0, max_tokens=32, timeout=90,
                              extra_body={"seed": 73, "grammar": grammar})
            ms = round(1000 * (time.monotonic() - start))
            choice = result.choices[0]
            if result.model != model or choice.finish_reason != "stop":
                raise ValueError("Invalid completion")
            completed += 1
            return (choice.message.content, ms,
                    result.usage.prompt_tokens + result.usage.completion_tokens)

        rows = list(play(ask))
    if completed != 720:
        raise ValueError("Incomplete inference")
    return {"calls": completed, "conditions": certify(rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("server", "weights", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        report = collect(args.server, args.weights)
        with args.output.open("x") as stream:
            print(json.dumps(report, indent=2), file=stream)

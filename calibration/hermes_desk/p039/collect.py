"""Single-pass supervised Hermes run with a fresh home and local server only."""
import argparse
from contextlib import ExitStack
from importlib.metadata import version
import json
import os
from pathlib import Path
import tempfile
import time

from ..collect import inference
from . import protocol as p


def collect(server, weights, stream):
    from agent.auxiliary_client import call_llm

    with ExitStack() as stack:
        active = None
        url = None

        def ask(meta, messages, grammar):
            nonlocal active, url
            model = meta[1]
            if model != active:
                stack.close()
                url = stack.enter_context(inference(server, weights, model, 19039))
                active = model
            started = time.monotonic()
            result = call_llm(provider="custom", model=model, base_url=url, api_key="local",
                              messages=messages, temperature=0, max_tokens=32, timeout=90,
                              extra_body={"seed": 73, "grammar": grammar})
            choice = result.choices[0]
            row = [*meta, choice.message.content, round(1000*(time.monotonic()-started)),
                   result.usage.prompt_tokens, result.usage.completion_tokens]
            line = json.dumps(row, separators=(",", ":"))
            print(line, file=stream, flush=True)
            print("P039_ROW " + line, flush=True)
            if result.model != model or choice.finish_reason != "stop":
                raise ValueError("Invalid completion")
            return choice.message.content

        p.play(ask)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("server", "weights", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp, args.output.open("x") as stream:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        collect(args.server, args.weights, stream)

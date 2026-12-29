"""Run the two discovery rounds and the held-out panel on local CPU models."""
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


def collect(server, weights, out):
    from agent.auxiliary_client import call_llm

    with ExitStack() as stack:
        active, url = None, None

        def ask(meta, messages, grammar):
            nonlocal active, url
            model = meta["model"]
            if active != model:
                stack.close()
                port = 17701 + p.MODELS_ONCE.index(model)
                url = stack.enter_context(inference(server, weights, model, port))
                active = model
            started = time.monotonic()
            result = call_llm(provider="custom", model=model, base_url=url, api_key="local",
                              messages=messages, temperature=0, max_tokens=32, timeout=90,
                              extra_body={"seed": 73, "grammar": grammar})
            ms = round(1000 * (time.monotonic() - started))
            choice = result.choices[0]
            if result.model != model or choice.finish_reason != "stop":
                raise ValueError("Invalid completion")
            answer = choice.message.content
            print(json.dumps(dict(**meta, answer=answer, ms=ms, in_tokens=result.usage.prompt_tokens,
                                  out_tokens=result.usage.completion_tokens), separators=(",", ":")),
                  file=out, flush=True)
            return answer

        return p.run(ask)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("server", "weights", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp, args.output.open("x") as stream:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        records = collect(args.server, args.weights, stream)
    history, tests, usage = p.replay(args.output)
    if records != (history, tests):
        raise ValueError("Replay mismatch")
    print(json.dumps(usage))

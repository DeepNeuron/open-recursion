"""Fresh supervised local inference. No tools, world IDs or answer keys in model inputs."""
import argparse
import json
import os
import tempfile
import time
from contextlib import ExitStack
from importlib.metadata import version
from pathlib import Path

from ..collect import WEIGHTS, inference
from .protocol import replay, run


def collect(urls, out):
    from agent.auxiliary_client import call_llm

    def ask(meta, messages, grammar):
        model = meta["model"]
        start = time.monotonic()
        result = call_llm(provider="custom", model=model, base_url=urls[model], api_key="local",
                          messages=messages, temperature=0, max_tokens=64, timeout=90,
                          extra_body={"seed": 73, "grammar": grammar})
        ms = round(1000*(time.monotonic()-start))
        choice = result.choices[0]
        if result.model != model or choice.finish_reason != "stop":
            raise ValueError("Invalid completion")
        answer = choice.message.content
        print(json.dumps(dict(**meta, answer=answer, ms=ms, in_tokens=result.usage.prompt_tokens,
                              out_tokens=result.usage.completion_tokens), separators=(",", ":")),
              file=out, flush=True)
        return answer

    return run(ask)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("server", "weights", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        urls = {m: stack.enter_context(inference(args.server, args.weights, m, port))
                for port, m in enumerate(WEIGHTS, 17301)}
        with args.output.open("x", encoding="utf-8") as out:
            live = collect(urls, out)
    saved, usage = replay(args.output)
    if live != saved:
        raise ValueError("Replay mismatch")
    print(json.dumps(usage))


if __name__ == "__main__":
    main()

"""Run the frozen counterexample repair panel through Hermes."""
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


def collect(server, weights, out, prefix=()):
    from agent.auxiliary_client import call_llm

    prior = iter(prefix)
    with ExitStack() as stack:
        active, url = None, None

        def ask(meta, messages, grammar):
            nonlocal active, url
            row = next(prior, None)
            if row is not None:
                return p.prior.validate(row, meta)
            model = meta["model"]
            if active != model:
                stack.close()
                port = 18901 + p.MODELS_ONCE.index(model)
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
    parser.add_argument("--prefix", type=Path, help="Entire log from interrupted process")
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    prefix = args.prefix.read_text() if args.prefix else ""
    if prefix and (not prefix.endswith("\n") or len(prefix.splitlines()) >= p.LIMIT):
        raise ValueError("Expected complete rows of an unfinished run")
    with tempfile.TemporaryDirectory() as tmp, args.output.open("x") as stream:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        stream.write(prefix)
        stream.flush()
        records = collect(args.server, args.weights, stream, map(json.loads, prefix.splitlines()))
    books, usage = p.replay(args.output)
    if records != books:
        raise ValueError("Replay mismatch")
    print(json.dumps(usage))

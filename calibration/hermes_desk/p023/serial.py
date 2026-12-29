"""One process per model in sequence. Keep live chronology and verify canonical replay."""
import argparse
import json
import os
import tempfile
import time
from importlib.metadata import version
from pathlib import Path

from ..collect import WEIGHTS, inference
from . import protocol as p


def batch(model, url, live):
    from agent.auxiliary_client import call_llm

    def ask(meta, messages, grammar):
        if model != meta["model"]:
            raise ValueError("Wrong model")
        start = time.monotonic()
        result = call_llm(provider="custom", model=model, base_url=url, api_key="local",
                          messages=messages, temperature=0, max_tokens=32, timeout=90,
                          extra_body={"seed": 73, "grammar": grammar})
        ms = round(1000*(time.monotonic()-start))
        choice = result.choices[0]
        if result.model != model or choice.finish_reason != "stop":
            raise ValueError("Invalid completion")
        answer = choice.message.content
        print(json.dumps(dict(**meta, answer=answer, ms=ms, in_tokens=result.usage.prompt_tokens,
                              out_tokens=result.usage.completion_tokens), separators=(",", ":")),
              file=live, flush=True)
        return answer

    for rack in p.lab.RACKS:
        for order in p.lab.ORDERS:
            for seat, assigned in zip(p.SEATS, p.MODELS, strict=True):
                if assigned != model:
                    continue
                key = rack, order, seat
                draft = ask(*p.job(*key))
                p.lab.probes(rack, order, draft)
                for arm in p.ARMS:
                    answer = ask(*p.job(*key, arm, draft))
                    if answer != "BLIND":
                        p.lab.probes(rack, order, answer)


def canonical(trace, output):
    records = [json.loads(line) for line in trace.read_text().splitlines()]
    index = {r["id"]: r for r in records}
    if len(records) != 324 or len(index) != 324:
        raise ValueError("Incomplete batch")
    with output.open("x", encoding="utf-8") as out:
        def read(meta, messages, grammar):
            row = index.pop(meta["id"])
            if any(row[k] != v for k, v in meta.items()):
                raise ValueError("Unbound response")
            print(json.dumps(row, separators=(",", ":")), file=out)
            return row["answer"]
        answers = p.run(read)
    saved, usage = p.replay(output)
    if answers != saved or index:
        raise ValueError("Replay mismatch")
    return usage


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("server", "weights", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    trace = args.output.with_suffix(".live.jsonl")
    if args.output.exists():
        raise FileExistsError(args.output)
    with tempfile.TemporaryDirectory() as tmp, trace.open("x", encoding="utf-8") as live:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        for port, model in enumerate(WEIGHTS, 17601):
            with inference(args.server, args.weights, model, port) as endpoint:
                batch(model, endpoint, live)
    print(json.dumps(canonical(trace, args.output)))

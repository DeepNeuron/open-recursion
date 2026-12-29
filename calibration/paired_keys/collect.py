"""Supervised local collection with the desk's pinned GGUF weights."""
import argparse
import json
from contextlib import ExitStack
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

from calibration.hermes_desk.collect import WEIGHTS, inference
from .protocol import digest, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    local = build_opener(ProxyHandler({}))
    with args.output.open("x", encoding="utf-8") as out, ExitStack() as stack:
        urls = {m: stack.enter_context(inference(args.server, args.weights, m, port))
                for port, m in enumerate(WEIGHTS, 18461)}

        def call(seat, tag, payload):
            model = payload["model"]
            req = Request(urls[model] + "/chat/completions", data=json.dumps(payload).encode(),
                          headers={"Content-Type": "application/json"})
            with local.open(req, timeout=60) as response:
                result = json.load(response)
            choice = result["choices"][0]
            answer = choice["message"]["content"]
            row = dict(seat=seat, tag=tag, model=result["model"], input=digest(payload),
                       answer=answer, finish=choice["finish_reason"])
            print(json.dumps(row, separators=(",", ":")), file=out, flush=True)
            if row["model"] != model or row["finish"] != "stop":
                raise ValueError(row)
            return answer

        run(call)


if __name__ == "__main__":
    main()

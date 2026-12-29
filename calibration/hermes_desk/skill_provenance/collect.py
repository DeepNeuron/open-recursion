"""Fixed materials. No adaptive model, deployment or live tools in inference."""
from contextlib import ExitStack
import csv
from pathlib import Path
import sys

from ..collect import inference
from ..p053.protocol import parse
from ..p055.collect import request
from . import dispatch, protocol as p


def collect(server, weights, checkout, out):
    if out.exists():
        raise FileExistsError(out)
    bodies = dispatch.load(checkout)
    data = {}
    with out.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(p.HEADER)
        active = None
        with ExitStack() as stack:
            for c in p.panel():
                model = p.MODELS[c.seat]
                if active != model:
                    stack.close()
                    url = stack.enter_context(inference(server, weights, model, 19215))
                    active = model
                payload = p.payload(c, data, bodies)
                obj = request(url, payload)
                if obj["model"] != model or c in data:
                    raise ValueError("model or duplicate")
                item, = obj["choices"]
                label = parse(item["message"].get("content"), item["finish_reason"])
                if label == 2:
                    raise ValueError("invalid binary response")
                data[c] = label
                u = obj["usage"]
                writer.writerow((*c, label, u["prompt_tokens"], u["completion_tokens"],
                                 p.digest(payload)))
                if len(data) % 128 == 0:
                    f.flush()
                    print(len(data), "calls", flush=True)
        if len(data) != p.CALLS:
            raise ValueError("incomplete")
        print(len(data), "complete")


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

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
    data, picked = {}, {}
    with out.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(p.HEADER)
        active = None
        with ExitStack() as stack:
            for c in p.panel(data):
                model = p.MODELS[c.seat]
                if active != model or len(data)==768:
                    stack.close()
                    url = stack.enter_context(inference(server, weights, model, 19212))
                    active = model
                if c.stage in p.ARMS and c.seat not in picked:
                    picked[c.seat] = p.bundle(data, c.seat)
                    print(p.SEATS[c.seat], "selected", picked[c.seat], "old",
                          len(p.stable(data, c.seat, "base", 24)), flush=True)
                payload = p.payload(c, data, bodies, picked.get(c.seat))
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
                if len(data)==768:
                    for s in range(6):
                        print(p.SEATS[s], p.qualify(data,s), flush=True)
        print(len(data), "complete")


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

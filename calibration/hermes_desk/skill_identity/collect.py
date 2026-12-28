"""Screen every role before any follow-up calls. Fail closed on transport or format errors."""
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
        for phase in ("screen", "follow"):
            active = None
            panel = p.screen() if phase == "screen" else p.follow(p.admitted(data))
            with ExitStack() as stack:
                for c in panel:
                    model = p.MODELS[c.seat]
                    if active != model:
                        stack.close()
                        url = stack.enter_context(inference(server, weights, model, 19209))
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
            if phase == "screen":
                for seat in range(6):
                    print(p.SEATS[seat], p.qualify(data, seat), flush=True)
        if len(data) != 768 + p.PER_ROLE*len(p.admitted(data)):
            raise ValueError("wrong size")
        print(len(data), "complete")


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

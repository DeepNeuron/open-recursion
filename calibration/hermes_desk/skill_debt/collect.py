"""Only the small label vocabulary, token counts and request digests are retained."""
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
    notes = {}
    active = None
    with ExitStack() as stack, out.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(p.HEADER)
        for index, c in enumerate(p.panel(), 1):
            model = p.MODELS[c.seat]
            if model != active:
                stack.close()
                url = stack.enter_context(inference(server, weights, model, 19193))
                active = model
            payload = p.payload(c, notes, bodies)
            result = request(url, payload)
            if result["model"] != model:
                raise ValueError("model")
            item, = result["choices"]
            label = parse(item["message"].get("content"), item["finish_reason"])
            if c.arm == "extract":
                notes[c.seat, c.world, c.probe] = label
            usage = result["usage"]
            writer.writerow((*c, label, usage["prompt_tokens"], usage["completion_tokens"],
                             p.digest(payload)))
            if index % 188 == 0:
                f.flush()
                print(index, "calls", flush=True)


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

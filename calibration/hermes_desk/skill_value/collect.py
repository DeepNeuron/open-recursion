"""One local run. Persist only coded synthetic choices, token counts and treatment IDs."""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import sys

from ..collect import inference
from ..p053.protocol import parse
from ..p055.collect import request
from . import dispatch, protocol as p


def code(text):
    return sha256(text.encode()).hexdigest() if text is not None else "-"


def collect(server, weights, checkout, out):
    if out.exists():
        raise FileExistsError(out)
    bodies = dispatch.load(checkout)
    notes = {}
    active = None
    with ExitStack() as stack, out.open("x") as f:
        print("seat,family,version,item,order,arm,label,prompt_tokens,completion_tokens,body_sha256", file=f)
        for index, c in enumerate(p.panel()):
            model = p.MODELS[c.seat]
            if model != active:
                stack.close()
                url = stack.enter_context(inference(server, weights, model, 19189))
                active = model
            key = c[:3]
            note = tuple(notes[key + (i,)] for i in range(2)) if c.arm == "learned" else None
            assigned = p.assigned(c, note)
            body = bodies[assigned] if assigned is not None else None
            result = request(url, p.payload(c, body))
            if result["model"] != model:
                raise ValueError("model")
            item, = result["choices"]
            label = parse(item["message"].get("content"), item["finish_reason"])
            if c.arm == "extract":
                notes[c[:4]] = label
            usage = result["usage"]
            row = (*c, label, usage["prompt_tokens"], usage["completion_tokens"], code(body))
            print(*row, sep=",", file=f, flush=True)
            if (index + 1) % 96 == 0:
                print(index+1, "calls", flush=True)


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

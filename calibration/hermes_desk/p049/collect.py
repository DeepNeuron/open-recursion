"""One native-first run. Transfer answers remain private to the runner."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys

from ..collect import inference
from ..p047.teachback.collect import request
from . import protocol as p, score


def collect(server, weights, folder):
    rows = []
    stage = "setup"
    active = None
    try:
        with ExitStack() as stack:
            for case in p.panel():
                model = p.MODELS[case.seat]
                if active != model:
                    stage = "server"
                    stack.close()
                    url = stack.enter_context(inference(server, weights, model, 19059))
                    active = model
                stage = "request"
                result = request(url, model, p.messages(case), p.GRAMMAR)
                stage = "format"
                item, = result["choices"]
                answer = item["message"]["content"]
                if (result["model"] != model or item["finish_reason"] != "stop"
                        or answer not in ("0", "1")):
                    raise ValueError("unexpected completion")
                usage = result["usage"]
                rows.append((case, answer, usage["prompt_tokens"] + usage["completion_tokens"]))
            stage = "shutdown"
        stage = "audit"
        report = score.release(rows)
        stage = "release"
        with (folder/"aggregate.json").open("x") as f:
            json.dump(report, f)
    except Exception as exc:
        (folder/"failure.json").write_text(json.dumps(dict(stage=stage,
            category=type(exc).__name__, completed=len(rows))))
        raise


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

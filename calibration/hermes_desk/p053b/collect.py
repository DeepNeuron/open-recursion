"""One supervised run. Individual answers remain private to the runner."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys

from ..collect import inference
from ..p047.teachback.collect import request
from . import protocol as p, score


def collect(server, weights, folder):
    rows = []
    answers = {}
    stage = "setup"
    active = None
    try:
        with ExitStack() as stack:
            for case in p.panel():
                model = p.MODELS[p.SEATS.index(case.seat)]
                if active != model:
                    stage = "server"
                    stack.close()
                    url = stack.enter_context(inference(server, weights, model, 19053))
                    active = model
                stage = "request"
                result = request(url, model, *p.request(case, answers))
                stage = "format"
                item, = result["choices"]
                answer = item["message"]["content"]
                if (result["model"] != model or item["finish_reason"] != "stop"
                        or not p.valid(case, answer)):
                    raise ValueError("unexpected completion")
                answers[case] = answer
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

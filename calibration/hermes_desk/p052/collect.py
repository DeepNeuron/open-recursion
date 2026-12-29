"""Only verified aggregate counts leave the runner."""
from contextlib import ExitStack
import json
from pathlib import Path
import sys

from ..collect import inference
from urllib.request import Request, urlopen
from . import protocol as p, score


def request(url, payload):
    request_data = Request(url+"/chat/completions",data=json.dumps(payload).encode(),
                           headers={"Content-Type":"application/json"})
    with urlopen(request_data,timeout=300) as response:
        return json.load(response)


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
                    url = stack.enter_context(inference(server, weights, model, 19062))
                    active = model
                stage = "request"
                result = request(url, p.payload(case))
                stage = "format"
                item, = result["choices"]
                if result["model"] != model:
                    raise ValueError("wrong model")
                answer = p.parse(case.arm,item["message"].get("content"),item["finish_reason"])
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

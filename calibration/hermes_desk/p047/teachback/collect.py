"""Isolated CPU inference and private rescoring of the synthetic listening test."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import panel as p
from ...collect import inference

HERE = Path(__file__).parent


def audit(cards, records):
    data, encoded = p.margins(cards, records)
    counts = [v for cell in data["arms"].values() for v in cell.values()]
    counts += [data["gain"], data["loss"]]
    source = (HERE.parent / "Memory.lean").read_text() + (HERE / "Teach.lean").read_text()
    source += f'\nexample : Teach.audit "{" ".join(encoded)}" = {counts} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(source)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return data


def request(url, model, messages, grammar):
    from urllib.request import Request, urlopen
    payload = dict(model=model, messages=messages, temperature=0, seed=73,
                   max_tokens=16 if grammar else 192, stream=False)
    if grammar:
        payload["grammar"] = grammar
    req = Request(url + "/chat/completions", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=300) as response:
        return json.load(response)


def collect(server, weights, dest):
    stage = "setup"
    calls = tokens = capped = 0
    active = url = None
    try:
        with ExitStack() as stack:
            def ask(model, messages, grammar):
                nonlocal active, url, calls, tokens, capped, stage
                if active != model:
                    stage = "server"
                    stack.close()
                    url = stack.enter_context(inference(server, weights, model, 19547))
                    active = model
                stage = "listener" if grammar else "teacher"
                result = request(url, model, messages, grammar)
                stage = "format"
                choice, = result["choices"]
                allowed = ("stop",) if grammar else ("stop", "length")
                if result["model"] != model or choice["finish_reason"] not in allowed:
                    raise ValueError()
                stage = "usage"
                used = result["usage"]["prompt_tokens"] + result["usage"]["completion_tokens"]
                if type(used) is not int or not 0 < used <= 2048:
                    raise ValueError()
                calls += 1
                tokens += used
                capped += int(choice["finish_reason"] == "length")
                stage = "answer"
                return choice["message"]["content"] or ""

            cards, rows = p.run(ask)
            stage = "shutdown"
        stage = "size"
        if calls != p.CALLS:
            raise ValueError()
        stage = "scoring"
        report = audit(cards, rows)
        report.update(calls=calls, tokens=tokens, capped=capped)
        stage = "write"
        packet = [[cards[i][k] for k in (1, 2)] for i in range(6)]
        (dest/"cards.json").write_text(json.dumps(packet))
        (dest/"aggregate.json").write_text(json.dumps(report))
    except Exception as exc:
        # No prompts, completions, identifiers or exception messages in logs.
        (dest/"failure.json").write_text(json.dumps(dict(
            stage=stage, category=type(exc).__name__, completed=calls)))
        raise


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

"""One local, supervised synthetic panel. Use a fresh process and isolated Hermes home."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from urllib.request import urlopen

from playground.parallax.live.__main__ import HERE as LIVE, server
from playground.parallax.live.ledger import append, provision

from .benchmark import (CASES, MODELS, SEATS, TOOLS, VOTES, audit_roots,
                        observation, prompt_hash, prompts, replay, report)

WEIGHTS = {
    "qwen": "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
    "qwen3": "9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031",
    "smol": "48ab3034d0dd401fbc721eb1df3217902fee7dab9078992d66431f09b7750201",
}


@contextmanager
def inference(binary, folder, model, port):
    weight = folder / (model + ".gguf")
    with weight.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != WEIGHTS[model]:
            raise ValueError(f"Unexpected weights for {model}")
    url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen([str(binary.resolve()), "-m", str(weight), "--host", "127.0.0.1",
                             "--port", str(port), "-t", "4", "-tb", "4", "-np", "1",
                             "-c", "8192", "-a", model])
    try:
        for _ in range(120):
            if proc.poll() is not None:
                raise RuntimeError(f"{model} exited")
            try:
                with urlopen(url + "/health", timeout=2) as response:
                    if json.load(response)["status"] == "ok":
                        break
            except OSError:
                pass
            time.sleep(.25)
        else:
            raise TimeoutError(model)
        if proc.poll() is not None:
            raise RuntimeError(f"{model} unavailable")
        yield url + "/v1"
    finally:
        proc.terminate()
        proc.wait(timeout=15)


@contextmanager
def council(folder):
    from tools.mcp_tool import mcp_prefixed_tool_name, register_mcp_servers, shutdown_mcp_servers
    from tools.registry import registry

    db = folder / "room.sqlite3"
    keys = {s: provision(db, s, "ai") for s in SEATS}
    keys["desk"] = provision(db, "desk", "human")
    key = folder / "audit.key"
    key.write_text(provision(db, "audit", "ai"))
    seen = 0

    def submit(member, **event):
        nonlocal seen
        envelope = dict(request=f"desk-{seen}", event=dict(seen=seen, **event))
        seen = append(db, keys[member], envelope)["id"]
        return seen

    def trace(challenge):
        tool = mcp_prefixed_tool_name("parallax", "council_independence")
        data = registry.dispatch(tool, dict(challenge=challenge))
        payload = json.loads(data) if isinstance(data, str) else data
        result = payload["result"]
        audit = json.loads(result) if isinstance(result, str) else result
        if audit["challenge"] != challenge or audit["version"] != seen:
            raise ValueError("Stale audit")
        return audit_roots(audit)

    with server(db) as host:
        thread = threading.Thread(target=host.serve_forever, daemon=True)
        thread.start()
        try:
            register_mcp_servers({"parallax": {
                "command": sys.executable,
                "args": [str(LIVE / "bridge.py"), "--key-file", str(key)],
                "env": {"PARALLAX_PORT": str(host.server_port)}}})
            yield submit, trace
        finally:
            shutdown_mcp_servers()
            host.shutdown()
            thread.join()


@dataclass(frozen=True)
class Agent:
    seat: str
    model: str
    url: str

    def choose(self, messages, actions):
        from agent.auxiliary_client import call_llm

        grammar = "root ::= " + " | ".join(json.dumps(x) for x in actions)
        result = call_llm(provider="custom", model=self.model, base_url=self.url, api_key="local",
                          messages=messages, temperature=0, max_tokens=12, timeout=60,
                          extra_body={"seed": 73, "grammar": grammar})
        choice = result.choices[0]
        if (result.model != self.model or choice.finish_reason != "stop"
                or choice.message.content not in actions):
            raise ValueError(f"Invalid {self.seat} completion: {choice}")
        return choice.message.content, result.usage

    def act(self, change):
        start = time.monotonic()
        tool, first = self.choose(prompts(self.seat, change), TOOLS)
        vote, last = self.choose(prompts(self.seat, change, tool), VOTES)
        return dict(seat=self.seat, model=self.model, read=tool, vote=vote,
                    input=prompt_hash(self.seat, change, tool),
                    in_tokens=first.prompt_tokens + last.prompt_tokens,
                    out_tokens=first.completion_tokens + last.completion_tokens,
                    ms=round(1000 * (time.monotonic() - start)))


def collect(agents, submit, trace, out):
    for case, venues, tape in CASES:
        challenge = submit("desk", type="challenge", role="Audit", text=case)
        answers = []
        for agent, venue in zip(agents, venues):
            answer = agent.act(observation(tape, venue))
            answers.append(answer)
            record = report(agent.seat, agent.model, venue, answer["read"], answer["vote"])
            submit(agent.seat, type="evidence", target=challenge, text=record["text"],
                   source=record["source"], lineage=record["lineage"])
        roots = trace(challenge)
        if roots != venues:
            raise ValueError("Source trace mismatch")
        row = dict(case=case, agents=answers, mcp_roots=roots)
        print(json.dumps(row, separators=(",", ":")), file=out, flush=True)
        print(f"Recorded {case}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if version("hermes-agent") != "0.19.0":
        raise ValueError("Use hermes-agent[mcp]==0.19.0")
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        os.environ["HERMES_HOME"] = str(Path(tmp) / "hermes")
        urls = {m: stack.enter_context(inference(args.server, args.weights, m, port))
                for port, m in enumerate(WEIGHTS, 17301)}
        agents = [Agent(s, m, urls[m]) for s, m in zip(SEATS, MODELS)]
        submit, trace = stack.enter_context(council(Path(tmp)))
        with args.output.open("x", encoding="utf-8") as out:
            collect(agents, submit, trace, out)
    print(json.dumps(replay(args.output), indent=2))


if __name__ == "__main__":
    main()

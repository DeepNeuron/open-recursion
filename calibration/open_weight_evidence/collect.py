"""Explicit opt-in to run one model on a dedicated local llama.cpp server."""

import argparse
import hashlib
import json
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from urllib import request as http
from urllib.error import URLError

from pilot import CASES, MODELS, fingerprint, packet, request, schedule

URL = "http://127.0.0.1:18084"


def call(path, data=None, timeout=1800):
    body = None if data is None else json.dumps(data).encode()
    req = http.Request(URL + path, data=body, headers={"Content-Type": "application/json"})
    with http.build_opener(http.ProxyHandler({})).open(req, timeout=timeout) as resp:
        return json.load(resp)


@contextmanager
def server(executable, weights, *, kv_cache="q8_0"):
    # PRE-0006 keeps its original context, flash attention and cache flags.
    context, flags = {
        "q8_0": ("6144", ["-fa", "--no-mmap"]),
        "f16": ("4864", ["--no-mmap"]),
    }[kv_cache]
    cmd = [str(executable.resolve()), "-m", str(weights.resolve()), "--host", "127.0.0.1",
           "--port", "18084", "-c", context, "-np", "1", "-t", "3", "-tb", "3",
           "-b", "512", "-ub", "256", "--no-webui", *flags,
           "-ctk", kv_cache, "-ctv", kv_cache]
    with subprocess.Popen(cmd) as process:
        try:
            for _ in range(120):
                if process.poll() is not None:
                    raise RuntimeError("server exited")
                try:
                    props = call("/props", timeout=2)
                except (URLError, TimeoutError):
                    time.sleep(1)
                    continue
                if props["model_path"] != cmd[2] or process.poll() is not None:
                    raise RuntimeError("wrong server")
                yield
                return
            raise TimeoutError("server startup")
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()


def trial(model, arm, name):
    prompt = packet(CASES[name], arm)
    result = call("/completion", request(prompt))
    return dict(model=model, arm=arm, case=name, prompt_sha256=fingerprint(prompt),
                output=result["content"], stop=result["stop_type"], truncated=result["truncated"],
                input_tokens=result["tokens_evaluated"], output_tokens=result["tokens_predicted"],
                prefill_tokens=result["timings"]["prompt_n"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", required=True, action="store_true")
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("executable", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.weights.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != MODELS[args.model]:
            raise ValueError("unexpected weights")
    with args.output.open("x", encoding="utf8") as out, server(args.executable, args.weights):
        for arm, name in schedule(args.model):
            try:
                row = trial(args.model, arm, name)
            except Exception as exc:
                print(json.dumps(dict(model=args.model, arm=arm, case=name,
                                      error=type(exc).__name__)), file=out, flush=True)
                raise
            print(json.dumps(row, separators=(",", ":")), file=out, flush=True)


if __name__ == "__main__":
    main()

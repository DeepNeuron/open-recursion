"""Run PRE-0007 with an explicit local server and verified Qwen3 weights."""

import argparse
import hashlib
import json
from pathlib import Path

import compact
import pilot
from collect import call, server


def check_budget():
    def count(prompt):
        result = call("/tokenize", dict(content=prompt, parse_special=True, add_special=True))
        return len(result["tokens"])

    for case in compact.CASES.values():
        lengths = {a: count(compact.packet(case, a)) for a in compact.ARMS}
        if not 0 < lengths["compact"] - lengths["baseline"] <= 500:
            raise ValueError("compact prompt exceeds budget")
        if max(lengths.values()) + 128 > 4864:
            raise ValueError("insufficient context")


def trial(model, arm, name):
    prompt = compact.packet(compact.CASES[name], arm)
    result = call("/completion", pilot.request(prompt))
    return dict(model=model, arm=arm, case=name, prompt_sha256=pilot.fingerprint(prompt),
                output=result["content"], stop=result["stop_type"], truncated=result["truncated"],
                input_tokens=result["tokens_evaluated"], output_tokens=result["tokens_predicted"],
                prefill_tokens=result["timings"]["prompt_n"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True)
    parser.add_argument("model", choices=pilot.MODELS)
    parser.add_argument("executable", type=Path)
    parser.add_argument("weights", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.weights.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != pilot.MODELS[args.model]:
            raise ValueError("unexpected weights")
    with args.output.open("x", encoding="utf8") as out:
        with server(args.executable, args.weights, kv_cache="f16"):
            check_budget()
            for arm, name in compact.schedule(args.model):
                try:
                    row = trial(args.model, arm, name)
                except Exception as error:
                    print(json.dumps(dict(model=args.model, arm=arm, case=name,
                                          error=type(error).__name__)), file=out, flush=True)
                    raise
                print(json.dumps(row, separators=(",", ":")), file=out, flush=True)
                if row["truncated"]:
                    raise RuntimeError("context overflow")


if __name__ == "__main__":
    main()

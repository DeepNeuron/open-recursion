"""Explicit live mode. Only structured choices and usage, no private session logs."""

import argparse
import concurrent.futures
import json
import subprocess
import tempfile
import time
from pathlib import Path

from benchmark import BUDGET, CASES, STRESS, costs, packet, schedule


def strict_object(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("duplicate field")
    return obj


def call(model, prompt):
    command = ["codex", "exec", "--json", "--ephemeral", "--ignore-user-config",
               "--skip-git-repo-check", "-s", "read-only", "-c", "project_doc_max_bytes=0",
               "-c", 'model_reasoning_effort="low"', "-c", "features.multi_agent=false",
               "-m", model, "-"]
    start = time.monotonic()
    log = {}
    try:
        with tempfile.TemporaryDirectory() as work:
            proc = subprocess.run(command, input=prompt, text=True, cwd=work,
                                  capture_output=True, timeout=180)
        if proc.returncode:
            return log, "transport"
        messages = []
        for line in proc.stdout.splitlines():
            event = json.loads(line)
            if event["type"] == "turn.completed":
                usage = event["usage"]
                log.update({k: usage[k] for k in ("input_tokens", "cached_input_tokens",
                                                  "output_tokens")})
            if event["type"] in ("item.started", "item.completed"):
                item = event["item"]
                if item["type"] not in ("agent_message", "reasoning"):
                    return log, "tool"
                if item["type"] == "agent_message" and event["type"] == "item.completed":
                    messages.append(item["text"])
        if not messages or "input_tokens" not in log:
            return log, "transport"
        return log, json.loads(messages[-1], object_pairs_hook=strict_object)
    except subprocess.TimeoutExpired:
        return log, "timeout"
    except OSError:
        return log, "transport"
    except (ValueError, TypeError, KeyError, RecursionError):
        return log, "malformed"
    finally:
        log["ms"] = round(1000 * (time.monotonic() - start))


def trial(slot, invoke=call, *, cases=CASES):
    model, name, arm = slot
    case = cases[name]
    row = dict(model=model, case=name, arm=arm, buy=[], answer=None, calls=[])
    for field in ("buy", "answer"):
        acquired = None if field == "buy" else row["buy"]
        log, result = invoke(model, packet(case, arm, acquired))
        row["calls"].append(log)
        if type(result) is not dict or set(result) != {field}:
            row["status"] = (result if result in ("timeout", "transport", "tool")
                             else "malformed")
            return row
        value = result[field]
        if field == "buy":
            try:
                price = costs(case, value)
            except ValueError:
                row["status"] = "malformed"
                return row
            if max(price) > BUDGET:
                row["status"] = "over_budget"
                return row
        elif type(value) is not str or value not in case["choices"]:
            row["status"] = "malformed"
            return row
        row[field] = value
    row["status"] = "ok"
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True)
    parser.add_argument("output", type=Path)
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    cases = STRESS if args.stress else CASES
    # Keep the randomized slot order in the file even if responses arrive out of order.
    with args.output.open("x", encoding="utf8") as out:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for i, row in enumerate(pool.map(lambda slot: trial(slot, cases=cases), schedule(cases)), 1):
                print(json.dumps(row, separators=(",", ":")), file=out, flush=True)
                print(i, row["status"], flush=True)


if __name__ == "__main__":
    main()

"""Offline replay. No model, server, credentials or network required."""

import argparse
import json
from pathlib import Path

from pilot import ARMS, CASES, HERE, MODELS, PAIRS, fingerprint, packet, schedule, score


def summarize(rows, check_prompts=False):
    expected = [(m, a, n) for m in MODELS for a, n in schedule(m)]
    if [(r["model"], r["arm"], r["case"]) for r in rows] != expected:
        raise ValueError("expected the complete registered schedule in order")
    scores = {}
    totals = {a: 0 for a in ARMS}
    report = {}
    for row in rows:
        model, arm, name = row["model"], row["arm"], row["case"]
        if "error" in row or row["truncated"] is not False:
            raise ValueError("failed execution")
        if check_prompts and fingerprint(packet(CASES[name], arm)) != row["prompt_sha256"]:
            raise ValueError(f"prompt changed for {model} {arm} {name}")
        for key in ("input_tokens", "output_tokens", "prefill_tokens"):
            if type(row[key]) is not int or row[key] < 0:
                raise ValueError(f"invalid count for {key}")
        if row["input_tokens"] + row["output_tokens"] > 6144:
            raise ValueError("context exceeded")
        scores[model, arm, name] = score(CASES[name], row)
    for model in MODELS:
        report[model] = {}
        for arm in ARMS:
            group = [r for r in rows if (r["model"], r["arm"]) == (model, arm)]
            triples = [scores[model, arm, n] for n in CASES]
            verdict, evidence, joint = map(sum, zip(*triples))
            twins = sum(all(scores[model, arm, f"{p['pair']}-{i}"][2] for i in (0, 1))
                        for p in PAIRS)
            totals[arm] += joint
            report[model][arm] = dict(verdict=verdict, evidence=evidence, joint=joint,
                                      twins=twins, input_tokens=sum(r["input_tokens"] for r in group),
                                      output_tokens=sum(r["output_tokens"] for r in group))
        changes = {n: scores[model, "skills", n][2] - scores[model, "baseline", n][2]
                   for n in CASES}
        report[model]["wins"] = [n for n, d in changes.items() if d > 0]
        report[model]["losses"] = [n for n, d in changes.items() if d < 0]
        report[model]["ties"] = list(changes.values()).count(0)
    delta = totals["skills"] - totals["baseline"]
    report["joint"] = totals
    report["outcome"] = "supports" if delta > 0 else "refutes" if delta < 0 else "inconclusive"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-prompts", action="store_true", help="requires original guide versions")
    parser.add_argument("ledger", nargs="?", type=Path, default=HERE / "trials.jsonl")
    args = parser.parse_args()
    data = [json.loads(line) for line in args.ledger.read_text(encoding="utf8").splitlines()]
    print(json.dumps(summarize(data, args.check_prompts), indent=2))

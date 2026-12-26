"""PRE-0007. Compare guide delivery using the PRE-0006 task and scorer."""

import argparse
import json
import random
import re
from pathlib import Path

import pilot

ROOT = pilot.HERE / "compression"
ARMS = ("baseline", "full", "compact", "routed")
PAIRS = json.loads((ROOT / "cases.json").read_text(encoding="utf8"))
CASES = {
    f"{pair['pair']}-{i}": dict(claim=pair["claim"], cite=pair["cite"], key=key,
                               docs=pair["docs"] | (pair["change"] if i else {}))
    for pair in PAIRS for i, key in enumerate(pair["keys"])
}
COMPACT = (ROOT / "compact.md").read_text(encoding="utf8")
ROUTES = (
    (r"\b(attempt|retry|terminal event)\b", "evidence-binding"),
    (r"\b(revision|snapshot|version)\b", "revision-audit"),
    (r"\b(blind(ed)?|independent|independence)\b", "independent-review"),
    (r"\b(distinguish|next observation|discriminate)\b", "generative-evidence"),
)


def route(claim):
    for pattern, name in ROUTES:
        if re.search(pattern, claim, re.IGNORECASE):
            return name
    return "claim-audit"


def schedule(model):
    if model not in pilot.MODELS:
        raise ValueError(model)
    names = list(CASES)
    random.Random(184).shuffle(names)
    # Block by guide for prefix reuse in every arm. Reverse arms across models.
    names.sort(key=lambda name: route(CASES[name]["claim"]))
    order = ARMS if model == "4B" else ARMS[::-1]
    return [(arm, name) for arm in order for name in names]


def packet(case, arm):
    if arm in ("baseline", "full"):
        return pilot.packet(case, "baseline" if arm == "baseline" else "skills")
    if arm == "compact":
        guide = COMPACT
    elif arm == "routed":
        path = pilot.HERE.parents[1] / "skills" / route(case["claim"]) / "SKILL.md"
        guide = path.read_text(encoding="utf8")
    else:
        raise ValueError(arm)
    marker = "\nFor this exercise return only one JSON object."
    base = pilot.packet(case, "baseline")
    if base.count(marker) != 1:
        raise ValueError("unexpected template")
    return base.replace(marker, "\n\nApply these guides where relevant.\n\n" + guide + marker)


def summarize(rows, check_prompts=False):
    slots = [(m, a, n) for m in pilot.MODELS for a, n in schedule(m)]
    if [(r["model"], r["arm"], r["case"]) for r in rows] != slots:
        raise ValueError("incomplete or out-of-order ledger")
    scores = {}
    for (model, arm, name), row in zip(slots, rows):
        if "error" in row or row["truncated"] is not False:
            raise ValueError("failed execution")
        if check_prompts and pilot.fingerprint(packet(CASES[name], arm)) != row["prompt_sha256"]:
            raise ValueError("prompt mismatch")
        for field in ("input_tokens", "prefill_tokens", "output_tokens"):
            if type(row[field]) is not int or row[field] < 0:
                raise ValueError("invalid token count")
        if (not 0 < row["input_tokens"] <= 4864 - row["output_tokens"]
                or row["prefill_tokens"] > row["input_tokens"] or row["output_tokens"] > 128):
            raise ValueError("invalid context or generation length")
        scores[model, arm, name] = pilot.score(CASES[name], row)

    results = {}
    for model in [*pilot.MODELS, "pooled"]:
        group = [r for r in rows if model in ("pooled", r["model"])]
        report = results[model] = {}
        for arm in ARMS:
            block = [r for r in group if r["arm"] == arm]
            keys = [(r["model"], r["case"]) for r in block]
            v, e, j = map(sum, zip(*(scores[m, arm, n] for m, n in keys)))
            twins = sum(scores[m, arm, n][2] and scores[m, arm, n[:-1] + "1"][2]
                        for m, n in keys if n.endswith("-0"))
            report[arm] = dict(verdict=v, citations=e, joint=j, twins=twins,
                               input_tokens=sum(r["input_tokens"] for r in block),
                               output_tokens=sum(r["output_tokens"] for r in block))
            if arm != "compact":
                diff = [scores[m, "compact", n][2] - scores[m, arm, n][2] for m, n in keys]
                report[arm]["compact_wins_losses_ties"] = [diff.count(i) for i in (1, -1, 0)]
        extra = [c["input_tokens"] - b["input_tokens"]
                 for c, b in zip([r for r in group if r["arm"] == "compact"],
                                 [r for r in group if r["arm"] == "baseline"])]
        report["compact"]["max_added_tokens"] = max(extra)
        if not all(0 < n <= 500 for n in extra):
            raise ValueError("compact budget violation")
    delta = results["pooled"]["compact"]["joint"] - results["pooled"]["full"]["joint"]
    results["outcome"] = "supports" if delta > 0 else "refutes" if delta < 0 else "inconclusive"
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", nargs="?", type=Path, default=ROOT / "trials.jsonl")
    parser.add_argument("--check-prompts", action="store_true")
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.ledger.read_text(encoding="utf8").splitlines()]
    print(json.dumps(summarize(rows, args.check_prompts), indent=2))

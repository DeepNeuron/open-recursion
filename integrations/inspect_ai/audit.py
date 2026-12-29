"""Read two Inspect logs and replay fixed classification answers against a separate key."""

import argparse
import json
from collections import Counter
from pathlib import Path

ARMS = ("baseline", "candidate")


def text(value):
    return isinstance(value, str) and bool(value.strip())


def slot(sample_id, epoch):
    if not (type(sample_id) is int or text(sample_id)):
        raise ValueError("Expected a string or integer sample ID")
    if type(epoch) is not int or epoch < 1:
        raise ValueError("Expected a positive integer epoch")
    return sample_id, epoch


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate field in the review file")
    return dict(pairs)


def plan(review):
    if not isinstance(review, dict) or not text(review.get("source")):
        raise ValueError("Name the source of the reference answers")
    cases = review.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Supply a nonempty list of planned cases")
    result = {}
    for case in cases:
        if not isinstance(case, dict) or set(case) != {"id", "epoch", "input", "expected"}:
            raise ValueError("Each case requires id, epoch, input and expected")
        key = slot(case["id"], case["epoch"])
        if key in result:
            raise ValueError("Duplicate planned sample and epoch")
        if not text(case["input"]) or not text(case["expected"]):
            raise ValueError("Expected nonempty text for input and expected")
        result[key] = case
    return result


def index(log, cases):
    samples = {}
    for sample in log.samples or []:
        key = slot(sample.id, sample.epoch)
        if key in samples or key not in cases:
            raise ValueError("Duplicate or unplanned sample and epoch")
        if sample.input != cases[key]["input"]:
            raise ValueError("Logged input differs from the review file")
        samples[key] = sample
    return samples


def status(sample, scorer):
    if sample is None:
        return "missing"
    if sample.invalidation is not None:
        return "invalidated"
    if sample.error is not None:
        return "error"
    if sample.limit is not None:
        return "limited"
    score = (sample.scores or {}).get(scorer)
    if score is None or score.value is None:
        return "unscored"
    if score.value not in ("C", "I") or not text(sample.target):
        return "unsupported"
    answer = sample.output.completion
    if not text(answer):
        return "no_answer"
    if (answer == sample.target) != (score.value == "C"):
        return "score_mismatch"
    return "scored"


def ranking(counts):
    a, b = counts
    winner = "tie" if a == b else "baseline" if a > b else "candidate"
    return {"correct": dict(zip(ARMS, counts)), "winner": winner}


def audit(baseline, candidate, review, scorer="match"):
    """Compare per-epoch exact string matches. Never change an Inspect score."""
    cases = plan(review)
    logs = (baseline, candidate)
    if not text(scorer):
        raise ValueError("Name the score to audit")
    if (baseline.eval.task, baseline.eval.task_version) != (
        candidate.eval.task,
        candidate.eval.task_version,
    ):
        raise ValueError("Expected logs from the same task")
    if (
        not all(text(log.eval.task_id) for log in logs)
        or baseline.eval.task_id == candidate.eval.task_id
    ):
        raise ValueError("Expected two distinct task runs")
    samples = [index(log, cases) for log in logs]
    blockers = []
    runs = {}
    for arm, log in zip(ARMS, logs):
        runs[arm] = {
            "task_id": log.eval.task_id,
            "status": log.status,
            "total_samples": log.total_samples,
            "coverage": Counter(),
        }
        if log.status != "success" or log.invalidated:
            blockers.append(f"{arm}: incomplete or invalidated log")
        if log.total_samples is not None and log.total_samples != len(cases):
            blockers.append(f"{arm}: planned count differs from log")

    rows = []
    original, reviewed = [0, 0], [0, 0]
    for key, case in cases.items():
        pair = [arm.get(key) for arm in samples]
        states = [status(s, scorer) for s in pair]
        for arm, state in zip(ARMS, states):
            runs[arm]["coverage"][state] += 1
        row = {"id": key[0], "epoch": key[1], "status": dict(zip(ARMS, states))}
        rows.append(row)
        if states != ["scored", "scored"]:
            continue
        if pair[0].target != pair[1].target:
            row["shared_target"] = False
            continue
        row["shared_target"] = True
        row["reference_disagrees"] = pair[0].target != case["expected"]
        row["changed_scores"] = []
        for i, sample in enumerate(pair):
            old = sample.scores[scorer].value == "C"
            new = sample.output.completion == case["expected"]
            original[i] += old
            reviewed[i] += new
            if old != new:
                row["changed_scores"].append(ARMS[i])
    if any("shared_target" not in row for row in rows):
        blockers.append("Some planned pairs lack two usable scores")
    if any(row.get("shared_target") is False for row in rows):
        blockers.append("The logged targets differ between runs")

    comparison = None
    if not blockers:
        before, after = ranking(original), ranking(reviewed)
        comparison = {
            "logged": before,
            "reference": after,
            "winner_changed": before["winner"] != after["winner"],
        }
    return {
        "planned_per_run": len(cases),
        "scorer": scorer,
        "runs": runs,
        "replay_rule": "exact_string_per_epoch",
        "reference_source": review["source"],
        "independence": "unverified",
        "cases": rows,
        "blockers": blockers,
        "comparison": comparison,
    }


def read_log(path):
    from inspect_ai.log import read_eval_log

    if path.suffix not in (".eval", ".json") or not path.is_file():
        raise ValueError("Expected a local .eval or .json file")
    with path.open("rb") as stream:
        try:
            return read_eval_log(stream, format=path.suffix[1:])
        except Exception as exc:
            # Inspect and its decoders may include private sample text in errors.
            raise ValueError(
                f"Cannot read Inspect log {path.name} ({type(exc).__name__})"
            ) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--scorer", default="match", help="Inspect score name")
    args = parser.parse_args()
    try:
        review = json.loads(
            args.review.read_text(encoding="utf-8"), object_pairs_hook=unique_fields
        )
        result = audit(read_log(args.baseline), read_log(args.candidate), review, args.scorer)
    except ImportError:
        parser.error("Install the optional inspect-ai dependency (see README)")
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 1 if result["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

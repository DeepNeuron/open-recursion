"""Aggregate locked human grades against a preregistered answer key (stdlib only)."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import random
import re
from stat import S_ISREG


ARMS = ("first", "same", "different")
VERDICTS = {"support", "challenge"}
ANSWERS = {f"{v}-{q}" for v in VERDICTS for q in ("grounded", "ungrounded")}
FAILURES = {"invalid", "timeout", "error", "unrun"}
KEY_FIELDS = {"family", "truth", "first_model", "basis"}


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f"duplicate JSON field: {name}")
        result[name] = value
    return result


def _read_file(path, label):
    try:
        # Keep the CLI spelling. Path("key.json/.") would select "key.json".
        # Check the file type before opening so a named pipe cannot block.
        if os.path.basename(path) in ("", ".", "..") or not S_ISREG(os.stat(path).st_mode):
            raise ValueError(f"{label}: expected a regular file at {str(path)!r}")
        with open(path, "rb") as stream:
            return stream.read()
    except OSError as exc:
        raise ValueError(f"{label}: {exc}") from exc


def read_cases(raw, label="cases"):
    try:
        data = json.loads(raw, object_pairs_hook=unique_object)
    except RecursionError as exc:
        raise ValueError(f"{label}: JSON nesting exceeds the decoder limit") from exc
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from exc
    if not isinstance(data, dict) or not data:
        raise ValueError(f"{label}: expected a nonempty object indexed by case ID")
    return data


def require_id(value, kind):
    # json.loads(bytes) can preserve surrogate code units. A pair can then
    # serialize to the same JSON key as a single character in family_deltas.
    if not isinstance(value, str) or not value.strip() or re.search(r"[\ud800-\udfff]", value):
        raise ValueError(f"expected a nonblank Unicode {kind} ID")


def paired_interval(by_model):
    """Resample family deltas within each first-model stratum, in stable order."""
    rng = random.Random(1729)
    n = sum(len(deltas) for deltas in by_model.values())
    draws = []
    for _ in range(10000):
        total = sum(
            sum(rng.choices(by_model[model], k=len(by_model[model])))
            for model in sorted(by_model)
        )
        draws.append(total / n)
    draws.sort()
    return [draws[249], draws[9749]]


def summarize(key, grades, *, example=False):
    if key.keys() != grades.keys():
        raise ValueError("case IDs differ between the committed key and the grades")
    for case_id in key:
        require_id(case_id, "case")
    metrics = ("correct_grounded", "seeded_detected", "clean_false_alarms", *sorted(FAILURES))
    counts = {arm: Counter(dict.fromkeys(metrics, 0)) for arm in ARMS}
    for arm in ("same", "different"):
        counts[arm].update(seeded_first_misses_repaired=0, correct_first_lost=0)
    families = defaultdict(list)
    shared_seeded_misses = 0
    for case_id in sorted(key):
        case, row = key[case_id], grades[case_id]
        if not isinstance(case, dict) or set(case) != KEY_FIELDS:
            raise ValueError(f"{case_id}: invalid key entry")
        require_id(case["family"], "family")
        if not all(isinstance(value, str) and value.strip() for value in case.values()):
            raise ValueError(f"{case_id}: key fields must be nonempty text")
        truth = case["truth"]
        if truth not in VERDICTS or case["first_model"] not in ("A", "B"):
            raise ValueError(f"{case_id}: unknown truth or first model")
        if not isinstance(row, dict) or set(row) != set(ARMS):
            raise ValueError(f"{case_id}: expected first, same and different grades")
        if not all(isinstance(v, str) and v in ANSWERS | FAILURES for v in row.values()):
            raise ValueError(f"{case_id}: unknown grade")
        for grade in row.values():
            if grade.endswith("-grounded") and grade != truth + "-grounded":
                raise ValueError(f"{case_id}: a contrary verdict cannot receive grounded credit")
        if row["first"] in FAILURES and (row["same"], row["different"]) != ("unrun", "unrun"):
            raise ValueError(f"{case_id}: failed first pass requires two unrun revisions")

        seeded = truth == "challenge"
        correct = {arm: grade == truth + "-grounded" for arm, grade in row.items()}
        for arm, grade in row.items():
            tally = counts[arm]
            tally["correct_grounded"] += correct[arm]
            tally["seeded_detected"] += seeded and correct[arm]
            tally["clean_false_alarms"] += not seeded and grade.startswith("challenge-")
            if grade in FAILURES:
                tally[grade] += 1
            if arm != "first":
                tally["seeded_first_misses_repaired"] += seeded and not correct["first"] and correct[arm]
                tally["correct_first_lost"] += correct["first"] and not correct[arm]
        shared_seeded_misses += seeded and not correct["same"] and not correct["different"]
        delta = int(correct["different"]) - int(correct["same"])
        families[case["family"]].append((case["first_model"], truth, delta))

    by_model = defaultdict(list)
    family_deltas = {}
    for family, members in sorted(families.items()):
        models, truths, deltas = zip(*members)
        if len(members) != 2 or set(truths) != VERDICTS or len(set(models)) != 1:
            raise ValueError(f"{family}: expected one clean and one seeded case with one first model")
        family_deltas[family] = sum(deltas) / 2
        by_model[models[0]].append(family_deltas[family])
    sizes = {model: len(deltas) for model, deltas in by_model.items()}
    if example:
        if len(families) != 1:
            raise ValueError("the worked example requires one family")
    elif sizes != {"A": 12, "B": 12}:
        raise ValueError("the pilot requires 12 families per first model")

    return {
        "dataset": "worked example" if example else "pilot",
        "planned_cases": len(key),
        "seeded_cases": len(families),
        "clean_cases": len(families),
        "arms": counts,
        "shared_seeded_misses": shared_seeded_misses,
        "different_minus_same": sum(family_deltas.values()) / len(families),
        "family_deltas": family_deltas,
        "delta_by_first_model": {m: sum(ds) / len(ds) for m, ds in by_model.items()},
        "family_bootstrap_95": None if example else paired_interval(by_model),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key")
    parser.add_argument("grades")
    parser.add_argument("--key-sha256", required=True, action="append",
                        help="digest committed before the run")
    parser.add_argument("--grades-sha256", action="append",
                        help="optional SHA-256 of the published mapped grades file")
    parser.add_argument("--example", action="store_true", help="score a single teaching family")
    args = parser.parse_args()
    if len(set(args.key_sha256)) != 1:
        parser.error("conflicting --key-sha256 commitments")
    if args.grades_sha256 and len(set(args.grades_sha256)) != 1:
        parser.error("conflicting --grades-sha256 values")
    try:
        raw = _read_file(args.key, "answer key")
        if hashlib.sha256(raw).hexdigest() != args.key_sha256[0]:
            raise ValueError("answer key SHA-256 differs from the supplied commitment")
        key = read_cases(raw, "answer key")
        grades = _read_file(args.grades, "mapped grades")
        if args.grades_sha256 and hashlib.sha256(grades).hexdigest() != args.grades_sha256[0]:
            raise ValueError("mapped grades SHA-256 differs from the supplied digest")
        result = summarize(key, read_cases(grades, "mapped grades"), example=args.example)
        if args.grades_sha256:
            result["grades_sha256"] = args.grades_sha256[0]
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

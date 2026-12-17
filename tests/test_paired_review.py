import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest


PILOT = Path(__file__).resolve().parents[1] / "calibration" / "paired-review"
SPEC = importlib.util.spec_from_file_location("paired_review_score", PILOT / "score.py")
score = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(score)


def example():
    return [score.read_cases((PILOT / "example" / name).read_bytes())
            for name in ("key.json", "grades.json")]


def test_worked_example_cli_and_key_commitment():
    key = PILOT / "example/key.json"
    digest = hashlib.sha256(key.read_bytes()).hexdigest()
    assert digest in (PILOT / "README.md").read_text()
    command = [sys.executable, str(PILOT / "score.py"), str(key),
               str(PILOT / "example/grades.json"), "--example", "--key-sha256"]
    output = subprocess.check_output(command + [digest])
    assert subprocess.check_output(command + [digest, "--key-sha256", digest]) == output
    result = json.loads(output)
    assert result["different_minus_same"] == 0
    assert result["family_bootstrap_95"] is None
    different = result["arms"]["different"]
    assert different["seeded_first_misses_repaired"] == different["clean_false_alarms"] == 1
    assert different["correct_first_lost"] == different["correct_grounded"] == 1
    rejected = subprocess.run(command + ["0" * 64], capture_output=True, text=True)
    assert rejected.returncode == 2
    assert "SHA-256" in rejected.stderr


@pytest.mark.parametrize("matching_last", [True, False])
def test_conflicting_key_digests_never_produce_scores(tmp_path, matching_last):
    raw = (PILOT / "example/key.json").read_bytes()
    changed = tmp_path / "key.json"
    changed.write_bytes(raw + b"\n")  # Same answers, different commitment.
    original = hashlib.sha256(raw).hexdigest()
    current = hashlib.sha256(changed.read_bytes()).hexdigest()
    first, second = (original, current) if matching_last else (current, original)
    result = subprocess.run(
        [sys.executable, str(PILOT / "score.py"), "--example", "--key-sha256", first,
         str(changed), str(PILOT / "example/grades.json"), f"--key-sha256={second}"],
        capture_output=True, text=True,
    )
    assert result.returncode == 2 and not result.stdout
    assert "conflicting --key-sha256" in result.stderr


def test_failed_calls_stay_in_denominator():
    key, grades = example()
    grades["demo-01"] = {"first": "timeout", "same": "unrun", "different": "unrun"}
    grades["demo-02"]["different"] = "invalid"
    result = score.summarize(key, grades, example=True)
    assert result["planned_cases"] == 2
    assert result["arms"]["first"]["timeout"] == 1
    assert result["arms"]["different"]["unrun"] == result["arms"]["different"]["invalid"] == 1
    assert result["shared_seeded_misses"] == 1
    assert result["different_minus_same"] == -0.5


def test_rejects_missing_grade_or_invented_revision():
    key, grades = example()
    grades["demo-01"]["first"] = "error"
    with pytest.raises(ValueError, match="failed first pass"):
        score.summarize(key, grades, example=True)
    del grades["demo-01"]
    with pytest.raises(ValueError, match="case IDs differ"):
        score.summarize(key, grades, example=True)
    with pytest.raises(ValueError, match="duplicate JSON field"):
        score.read_cases('{"x": {}, "x": {}}')


def test_family_pairing_and_stratified_interval():
    key, grades = {}, {}
    for family in range(24):
        model = "A" if family < 12 else "B"
        for verdict in ("support", "challenge"):
            case_id = f"{family}-{verdict}"
            key[case_id] = {"family": str(family), "first_model": model,
                            "truth": verdict, "basis": "fixture"}
            grades[case_id] = {"first": "support-ungrounded", "same": verdict + "-ungrounded",
                               "different": verdict + "-grounded" if model == "A" else "timeout"}
    result = score.summarize(key, grades)
    assert result["family_bootstrap_95"] == [0.5, 0.5]
    assert result["delta_by_first_model"] == {"A": 1, "B": 0}
    assert result["different_minus_same"] == 0.5
    grades["0-challenge"]["different"] = "support-grounded"
    with pytest.raises(ValueError, match="contrary verdict"):
        score.summarize(key, grades)
    key["0-challenge"]["truth"] = "support"
    with pytest.raises(ValueError, match="one clean and one seeded"):
        score.summarize(key, grades)
    with pytest.raises(ValueError, match="12 families"):
        score.summarize(*example())

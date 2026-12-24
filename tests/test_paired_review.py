import hashlib
import importlib.util
import json
import os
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


def test_mapped_grades_digest_checks_the_file_used_for_scoring(tmp_path):
    key = PILOT / "example/key.json"
    raw = (PILOT / "example/grades.json").read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    mapped = tmp_path / "grades.json"
    mapped.write_bytes(raw)
    command = [sys.executable, str(PILOT / "score.py"), str(key), str(mapped),
               "--example", "--key-sha256", hashlib.sha256(key.read_bytes()).hexdigest()]
    original = json.loads(subprocess.check_output(command))
    assert "grades_sha256" not in original
    checked = command + ["--grades-sha256", digest]
    expected = {**original, "grades_sha256": digest}
    assert json.loads(subprocess.check_output(checked)) == expected
    assert json.loads(subprocess.check_output(checked + [f"--grades-sha256={digest}"])) == expected

    # The case IDs and answer key still match after a grade changes.
    changed = json.loads(raw)
    changed["demo-02"]["different"] = "support-grounded"
    mapped.write_bytes(json.dumps(changed).encode())
    assert json.loads(subprocess.check_output(command))["different_minus_same"] == 0.5
    for replacement in (mapped.read_bytes(), raw + b"\n", b"not JSON"):
        mapped.write_bytes(replacement)
        result = subprocess.run(checked, capture_output=True, text=True)
        assert result.returncode == 2 and not result.stdout
        assert "grades SHA-256" in result.stderr


def test_conflicting_grades_digests_stop_before_reading_inputs(tmp_path):
    for first, second in (("a", "b"), ("b", "a")):
        result = subprocess.run(
            [sys.executable, str(PILOT / "score.py"), str(tmp_path / "missing-key"),
             str(tmp_path / "missing-grades"), "--key-sha256", "0" * 64,
             "--grades-sha256", first * 64, "--grades-sha256", second * 64],
            capture_output=True, text=True,
        )
        assert result.returncode == 2 and not result.stdout
        assert "conflicting --grades-sha256" in result.stderr


@pytest.mark.parametrize("index,label", [(0, "answer key"), (1, "mapped grades")])
@pytest.mark.parametrize("bad", ["missing", "pipe", "malformed", "duplicate", "nested", "array"])
def test_input_error_names_file_and_emits_no_score(tmp_path, index, label, bad):
    files = [PILOT / "example" / name for name in ("key.json", "grades.json")]
    digests = [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
    target = tmp_path / "input"
    files[index] = target
    if bad == "pipe":
        if not hasattr(os, "mkfifo"):
            pytest.skip("named pipes unavailable")
        os.mkfifo(target)
    elif bad != "missing":
        raw = {
            "malformed": b"{", "duplicate": b'{"x": {}, "x": {}}',
            "nested": b"[" * 20000 + b"]" * 20000, "array": b"[]",
        }[bad]
        target.write_bytes(raw)
        digests[index] = hashlib.sha256(raw).hexdigest()
    result = subprocess.run(
        [sys.executable, str(PILOT / "score.py"), *map(str, files), "--example",
         "--key-sha256", digests[0], "--grades-sha256", digests[1]],
        capture_output=True, text=True, timeout=5,
    )
    assert result.returncode == 2 and not result.stdout
    assert label in result.stderr and "Traceback" not in result.stderr
    if bad == "pipe":
        assert "regular file" in result.stderr


@pytest.mark.parametrize("index,label", [(0, "answer key"), (1, "mapped grades")])
@pytest.mark.parametrize("suffix", [os.sep, os.sep + "."])
def test_directory_suffix_cannot_select_a_regular_file(index, label, suffix):
    files = [PILOT / "example" / name for name in ("key.json", "grades.json")]
    digests = [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
    paths = list(map(str, files))
    paths[index] += suffix
    result = subprocess.run(
        [sys.executable, str(PILOT / "score.py"), *paths, "--example",
         "--key-sha256", digests[0], "--grades-sha256", digests[1]],
        capture_output=True, text=True, timeout=5,
    )
    assert result.returncode == 2 and not result.stdout
    assert label in result.stderr and "Traceback" not in result.stderr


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


def synthetic_pilot():
    key, grades = {}, {}
    for family in range(24):
        model = "A" if family < 12 else "B"
        for verdict in ("support", "challenge"):
            case_id = f"{family}-{verdict}"
            key[case_id] = {"family": str(family), "first_model": model,
                            "truth": verdict, "basis": "fixture"}
            grades[case_id] = {"first": "support-ungrounded", "same": verdict + "-ungrounded",
                               "different": verdict + "-grounded" if model == "A" else "timeout"}
    return key, grades


def test_family_pairing_and_stratified_interval():
    key, grades = synthetic_pilot()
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


@pytest.mark.parametrize("bad", ["id-\ud83d", "id-\ude80", "id-\ud83d\ude80"])
def test_surrogates_cannot_identify_cases_or_families(bad):
    key, grades = example()
    for data in (key, grades):
        data[bad] = data.pop("demo-01")
    with pytest.raises(ValueError, match="case ID"):
        score.summarize(key, grades, example=True)

    key, grades = example()
    for case in key.values():
        case["family"] = bad
    with pytest.raises(ValueError, match="family ID"):
        score.summarize(key, grades, example=True)


def test_cli_preserves_distinct_family_deltas(tmp_path):
    key, grades = synthetic_pilot()
    path, ledger = tmp_path / "key.json", tmp_path / "grades.json"
    ledger.write_text(json.dumps(grades), encoding="utf-8")

    def run(raw):
        path.write_bytes(raw)
        return subprocess.run(
            [sys.executable, str(PILOT / "score.py"), str(path), str(ledger),
             "--key-sha256", hashlib.sha256(raw).hexdigest()],
            capture_output=True, text=True,
        )

    # A valid JSON escape pair denotes one character.
    family = "\U0001f680"
    for verdict in ("support", "challenge"):
        key[f"0-{verdict}"]["family"] = family
    valid = run(json.dumps(key).encode())
    assert valid.returncode == 0
    deltas = json.loads(valid.stdout, object_pairs_hook=score.unique_object)["family_deltas"]
    assert len(deltas) == 24 and deltas[family] == 1 and deltas["12"] == 0

    # Separately encoded halves would write a second delta under the same JSON key.
    for verdict in ("support", "challenge"):
        key[f"12-{verdict}"]["family"] = "\ud83d\ude80"
    broken = run(json.dumps(key, ensure_ascii=False).encode("utf-8", "surrogatepass"))
    assert broken.returncode == 2 and not broken.stdout
    assert "family ID" in broken.stderr and "Traceback" not in broken.stderr

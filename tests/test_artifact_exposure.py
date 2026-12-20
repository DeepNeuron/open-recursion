"""Synthetic developer checks for #26, written with knowledge of #20."""
import json
import shutil
import subprocess
import sys

import pytest

from test_validate import REPO, SHA, add_result, load_yaml, repo, write
from artifact_exposure import artifact_exposure
from validate import main as validate_main


RESULT = "results/RES-0001.yaml"
FLIPPED = SHA[:-1] + "b"


@pytest.fixture
def snapshot(tmp_path):
    shutil.copytree(REPO / "schemas", tmp_path / "schemas")
    (tmp_path / "results").mkdir()
    return tmp_path


def run_inventory(snapshot):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/artifact_exposure.py"), "--root", str(snapshot)],
        capture_output=True, text=True,
    )


def test_empty_corpus(snapshot):
    run = run_inventory(snapshot)
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    assert report == {
        "result_files": 0, "eligible_results": 0, "artifact_entries": 0,
        "results_with_repeated_paths": 0, "same_path_pairs": 0, "excluded": {},
    }


@pytest.mark.parametrize("relative", ["results", "schemas/result.schema.yaml"])
def test_missing_input_is_not_an_empty_corpus(snapshot, relative):
    path = snapshot / relative
    path.rename(path.with_suffix(".bak"))
    run = run_inventory(snapshot)
    assert run.returncode == 2
    assert "Traceback" not in run.stderr


def test_pairs_stay_within_each_result_and_exact_path(snapshot):
    add_result(snapshot)
    result = load_yaml(snapshot / RESULT)
    result["reproduction"]["artifacts"] = [
        {"path": path, "sha256": SHA}
        for path in ["a", "b", "a", "a", "b", "./a"]
    ]
    write(snapshot, RESULT, result)
    result["id"] = "RES-0002"
    result["reproduction"]["artifacts"] = [{"path": "a", "sha256": FLIPPED}]
    write(snapshot, "results/RES-0002.yaml", result)
    result["id"] = "RES-0003"
    result["reproduction"]["artifacts"] = []
    write(snapshot, "results/RES-0003.yaml", result)

    assert artifact_exposure(snapshot) == {
        "result_files": 3, "eligible_results": 3, "artifact_entries": 7,
        "results_with_repeated_paths": 1, "same_path_pairs": 4, "excluded": {},
    }


def test_invalid_records_do_not_mask_valid_neighbors(snapshot):
    add_result(snapshot)
    (snapshot / "results/RES-0002.yaml").write_text("id: [", encoding="utf-8")
    write(snapshot, "results/RES-0003.yaml", load_yaml(snapshot / RESULT))
    run = run_inventory(snapshot)
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    assert report["eligible_results"] == report["artifact_entries"] == 1
    assert report["results_with_repeated_paths"] == report["same_path_pairs"] == 0
    assert report["excluded"] == {
        "RES-0002.yaml": "unreadable YAML",
        "RES-0003.yaml": "ID differs from filename",
    }


@pytest.mark.parametrize("extra, expected_pairs, expected_rule", [
    pytest.param({"path": "out.csv", "sha256": SHA}, 1, None, id="same-digest"),
    pytest.param({"path": "out.csv", "sha256": FLIPPED}, 1, "ARTIFACT", id="one-bit-flip"),
    pytest.param({"path": "./out.csv", "sha256": FLIPPED}, 0, None, id="path-variant"),
    pytest.param({"path": "out.csv"}, 0, "SCHEMA", id="missing-digest"),
    pytest.param({"path": "out.csv", "sha256": SHA[:-1]}, 0, "SCHEMA", id="short-digest"),
])
def test_exposure_and_binding_cli(repo, capsys, extra, expected_pairs, expected_rule):
    add_result(repo)
    baseline = artifact_exposure(repo)
    result = load_yaml(repo / RESULT)
    # Interleave another path so an adjacent-only check would miss the conflict.
    result["reproduction"]["artifacts"].extend([{"path": "other.csv", "sha256": SHA}, extra])
    write(repo, RESULT, result)

    report = artifact_exposure(repo)
    assert report["same_path_pairs"] - baseline["same_path_pairs"] == expected_pairs
    if expected_rule == "SCHEMA":
        assert report["excluded"]["RES-0001.yaml"] == "fails result schema"
        assert report["artifact_entries"] == baseline["artifact_entries"] - 1
    else:
        assert "RES-0001.yaml" not in report["excluded"]
        assert report["artifact_entries"] == baseline["artifact_entries"] + 2
    status = validate_main(["--root", str(repo)])
    output = capsys.readouterr().out
    assert status == (1 if expected_rule else 0), output
    if expected_rule:
        assert output.startswith(f"[{expected_rule}] {RESULT}:")
        assert output.splitlines()[-1] == "1 violation(s)."


def test_json_escapes_preserve_artifact_path_identity(repo, capsys):
    add_result(repo)
    baseline = artifact_exposure(repo)
    result = load_yaml(repo / RESULT)
    result["reproduction"]["artifacts"] = [
        {"path": "🚀.csv", "sha256": SHA},
        {"path": "🚀.csv", "sha256": FLIPPED},
        {"path": r"\ud83d\ude80.csv", "sha256": SHA},
    ]
    # Escape only the first rocket. The third path contains literal backslashes.
    text = json.dumps(result, ensure_ascii=False).replace("🚀", r"\ud83d\ude80", 1)
    (repo / RESULT).write_text(text, encoding="utf-8")

    report = artifact_exposure(repo)
    assert report["same_path_pairs"] - baseline["same_path_pairs"] == 1
    assert validate_main(["--root", str(repo)]) == 1
    output = capsys.readouterr().out
    assert output.startswith(f"[ARTIFACT] {RESULT}:")
    assert "🚀.csv" in output and "[1]" in output and "[0]" in output
    assert output.splitlines()[-1] == "1 violation(s)."

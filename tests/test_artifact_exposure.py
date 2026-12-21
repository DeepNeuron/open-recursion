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


def test_misnamed_result_is_distinguishable_from_empty(snapshot):
    empty = artifact_exposure(snapshot)
    add_result(snapshot)
    (snapshot / RESULT).rename(snapshot / "results/RES-0001.yml")
    run = run_inventory(snapshot)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == {**empty, "unexpected_entries": ["RES-0001.yml"]}


def test_readme_directory_is_distinguishable_from_empty(snapshot):
    empty = artifact_exposure(snapshot)
    write(snapshot, "results/README.md/RES-0001.yaml", {})
    assert artifact_exposure(snapshot) == {**empty, "unexpected_entries": ["README.md"]}


def test_unexpected_entries_stay_outside_yaml_counts(snapshot):
    add_result(snapshot)
    folder = snapshot / "results"
    (folder / "README.md").touch()
    (folder / "RES-0002.yaml").write_text("id: [", encoding="utf-8")
    expected = artifact_exposure(snapshot)
    assert "unexpected_entries" not in expected
    assert expected["result_files"] == 2
    assert expected["excluded"] == {"RES-0002.yaml": "unreadable YAML"}

    (folder / "archive").mkdir()
    (folder / "RES-0004.yaml.txt").touch()
    (folder / "RES-0003.YAML").write_bytes(b"\xff")
    assert artifact_exposure(snapshot) == {
        **expected, "unexpected_entries": ["RES-0003.YAML", "RES-0004.yaml.txt", "archive"],
    }


@pytest.mark.parametrize("relative", ["results", "schemas/result.schema.yaml"])
def test_missing_input_is_not_an_empty_corpus(snapshot, relative):
    path = snapshot / relative
    path.rename(path.with_suffix(".bak"))
    run = run_inventory(snapshot)
    assert run.returncode == 2
    assert "Traceback" not in run.stderr


@pytest.mark.parametrize("record, field", [
    ({"name": "RES-0002"}, "id"),
    ({"id": "RES-0002"}, "reproduction.artifacts"),
    ({"id": "RES-0002", "reproduction": {"artifacts": {}}}, "reproduction.artifacts"),
    ({"id": "RES-0002", "reproduction": {"artifacts": ""}}, "reproduction.artifacts"),
    ({"id": "RES-0002", "reproduction": {"artifacts": [{"path": ["a"], "sha256": SHA}]}},
     "reproduction.artifacts[0]"),
    ({"id": "RES-0002", "reproduction": {"artifacts": [{"path": "a", "sha256": None}]}},
     "reproduction.artifacts[0]"),
])
def test_inventory_stops_when_snapshot_schema_allows_an_incompatible_record(snapshot, record, field):
    add_result(snapshot)
    write(snapshot, "schemas/result.schema.yaml", {"type": "object"})
    write(snapshot, "results/RES-0002.yaml", record)
    run = run_inventory(snapshot)
    assert run.returncode == 2 and not run.stdout
    assert "RES-0002.yaml" in run.stderr and field in run.stderr
    assert "Traceback" not in run.stderr


def test_inventory_uses_snapshot_schema_for_record_eligibility(snapshot):
    # This snapshot permits fewer fields, but still provides a usable manifest.
    write(snapshot, "schemas/result.schema.yaml", {"type": "object", "required": ["id"]})
    write(snapshot, RESULT, {"id": "RES-0001", "reproduction": {"artifacts": []}})
    write(snapshot, "results/RES-0002.yaml", {})
    report = artifact_exposure(snapshot)
    assert report["eligible_results"] == 1 and report["artifact_entries"] == 0
    assert report["excluded"] == {"RES-0002.yaml": "fails result schema"}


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
    pytest.param({"path": "out.csv", "sha256": SHA + "\n"}, 0, "SCHEMA", id="trailing-newline"),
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

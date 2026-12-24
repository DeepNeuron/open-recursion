"""Synthetic developer checks for #26, written with knowledge of #20."""
import json
import shutil
import subprocess
import sys

import pytest

from test_validate import REPO, SHA, add_result, load_yaml, repo, write
from artifact_exposure import artifact_exposure
from validate import main as validate_main, validate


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
        "results_with_repeated_paths": 0, "same_path_pairs": 0,
        "entries_after_first_for_path": 0, "entries_conflicting_with_first": 0,
        "matching_digest_pairs": 0, "conflicting_digest_pairs": 0,
        "results_with_digest_conflicts": 0, "excluded": {},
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
        "results_with_repeated_paths": 1, "same_path_pairs": 4,
        "entries_after_first_for_path": 3, "entries_conflicting_with_first": 0,
        "matching_digest_pairs": 4, "conflicting_digest_pairs": 0,
        "results_with_digest_conflicts": 0, "excluded": {},
    }


@pytest.mark.parametrize("digests, matching, conflicting, findings", [
    ("aaa", 3, 0, 0), ("aab", 1, 2, 1), ("baa", 1, 2, 2),
    ("aba", 1, 2, 1), ("abc", 0, 3, 2),
])
def test_digest_pairs_and_validator_findings(repo, digests, matching, conflicting, findings):
    add_result(repo)
    baseline = artifact_exposure(repo)
    result = load_yaml(repo / RESULT)
    result["reproduction"]["artifacts"] = [
        {"path": "out.csv", "sha256": digit * 64} for digit in digests
    ]
    write(repo, RESULT, result)
    run = run_inventory(repo)
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    expected = {
        "same_path_pairs": 3,
        "entries_after_first_for_path": 2,
        "entries_conflicting_with_first": findings,
        "matching_digest_pairs": matching,
        "conflicting_digest_pairs": conflicting,
        "results_with_digest_conflicts": int(conflicting > 0),
    }
    for key, count in expected.items():
        assert report[key] - baseline[key] == count, key

    # Compare the inventory with a separate run of the binding rule.
    assert [(f.code, f.path) for f in validate(repo)] == [("ARTIFACT", RESULT)] * findings


@pytest.mark.parametrize("paths, repeats", [("abacad", 2), ("abcabc", 3)])
def test_equal_pair_counts_can_have_different_numbers_of_repeats(repo, paths, repeats):
    add_result(repo)
    baseline = artifact_exposure(repo)
    result = load_yaml(repo / RESULT)
    # Each digest is distinct, so every occurrence after the first must
    # give one finding. Both manifests have three conflicting pairs.
    result["reproduction"]["artifacts"] = [
        {"path": path, "sha256": str(i) * 64} for i, path in enumerate(paths)
    ]
    write(repo, RESULT, result)
    report = artifact_exposure(repo)
    for key in ("same_path_pairs", "conflicting_digest_pairs"):
        assert report[key] - baseline[key] == 3
    assert report["entries_after_first_for_path"] - baseline["entries_after_first_for_path"] == repeats
    assert [(f.code, f.path) for f in validate(repo)] == [("ARTIFACT", RESULT)] * repeats


def test_each_path_keeps_its_first_digest_within_one_result(snapshot):
    add_result(snapshot)
    result = load_yaml(snapshot / RESULT)
    # The first result interleaves A,B,A for x and B,B,A for y. Each
    # path has one conflict with its first digest, even after a return to A.
    for rid, rows in [
        ("RES-0001", ["xa", "yb", "xb", "yb", "xa", "ya"]),
        ("RES-0002", ["xb", "xb"]),
    ]:
        result["id"] = rid
        result["reproduction"]["artifacts"] = [
            {"path": path, "sha256": digest * 64} for path, digest in rows
        ]
        write(snapshot, f"results/{rid}.yaml", result)
    report = artifact_exposure(snapshot)
    assert report["entries_after_first_for_path"] == 5
    assert report["entries_conflicting_with_first"] == 2
    assert report["conflicting_digest_pairs"] == 4


def test_conflicts_count_each_eligible_result_once(snapshot):
    add_result(snapshot)
    result = load_yaml(snapshot / RESULT)
    for i, paths in enumerate(["abab", "aa", "aa"], 1):
        result["id"] = f"RES-{i:04d}"
        result["reproduction"]["artifacts"] = [
            {"path": path, "sha256": str(index) * 64} for index, path in enumerate(paths)
        ]
        if i == 3:
            del result["reproduction"]["artifacts"][1]["sha256"]
        write(snapshot, f"results/{result['id']}.yaml", result)
    report = artifact_exposure(snapshot)
    assert report["excluded"] == {"RES-0003.yaml": "fails result schema"}
    assert report["entries_after_first_for_path"] == 3
    assert report["entries_conflicting_with_first"] == 3
    assert report["results_with_digest_conflicts"] == 2
    assert report["conflicting_digest_pairs"] == report["same_path_pairs"] == 3
    assert report["matching_digest_pairs"] == 0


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

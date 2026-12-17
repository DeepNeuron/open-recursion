import json
import subprocess
import sys

from test_validate import REPO, add_result, load_yaml, record_digest, repo, verification, write


def run(root, *args, result="RES-0001"):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/evidence_trail.py"), result, "--root", str(root), *args],
        capture_output=True, text=True, check=False,
    )


def test_trace_shows_links_pins_and_disagreement(repo):
    add_result(repo)
    digest = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    for number, pin, outcome in [(1, digest, "confirms"), (2, "0" * 64, "disputes"), (3, None, "partial")]:
        vid = f"VER-{number:04}"
        entry = verification(vid, "reviewer", "human-affiliated", method="reproduction")
        entry["outcome"] = outcome
        if pin is not None:
            entry["target_sha256"] = pin
        write(repo, f"verifications/{vid}.yaml", entry)
    write(repo, "verifications/VER-0004.yaml",
          verification("VER-0004", "reviewer", "human-affiliated", target="H-0001"))

    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["preregistration"]["id"] == "PRE-0001"
    assert report["hypothesis"]["available"]
    assert report["mixed_recorded_outcomes"]
    assert report["gaps"] == []
    assert [row["pin_status"] for row in report["verifications"]] == ["matches", "stale", "unpinned"]
    assert report["verifications"][0]["declared_independence"] == "human-affiliated"
    rendered = run(repo).stdout
    assert "[H-0001](hypotheses/H-0001.yaml)" in rendered
    assert "both confirms and disputes" in rendered


def test_missing_prereg_and_invalid_verification_are_visible(repo):
    add_result(repo)
    (repo / "prereg/PRE-0001.yaml").unlink()
    (repo / "verifications/VER-0001.yaml").write_text("target: [", encoding="utf-8")
    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["hypothesis"] is None
    assert report["verifications"] == []
    assert report["gaps"] == ["Missing prereg/PRE-0001.yaml", "Unreadable YAML: verifications/VER-0001.yaml"]


def test_missing_result_and_bad_id_have_distinct_exit_codes(repo):
    missing = run(repo, "--format", "json", result="RES-9999")
    assert missing.returncode == 1
    assert not json.loads(missing.stdout)["result"]["available"]
    invalid = run(repo, result="../RES-0001")
    assert invalid.returncode == 2
    assert "invalid result ID" in invalid.stderr


def test_check_scope_distinguishes_otherwise_identical_verifications(repo):
    add_result(repo)
    entry = verification("VER-0001", "reviewer", "human-affiliated", method="review")
    entry["outcome"] = "confirms"

    for checked in (["provenance"], ["semantic-correctness", "completeness"]):
        entry["checked"] = checked
        write(repo, "verifications/VER-0001.yaml", entry)
        structured = run(repo, "--format", "json")
        rendered = run(repo)
        assert structured.returncode == 0, structured.stderr
        assert rendered.returncode == 0, rendered.stderr
        assert json.loads(structured.stdout)["verifications"][0]["checked"] == checked
        assert f"review, confirms; checked: {', '.join(checked)};" in rendered.stdout


def test_missing_verification_directory_is_distinct_from_an_empty_one(tmp_path):
    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))

    missing = run(tmp_path, "--format", "json")
    assert missing.returncode == 0, missing.stderr
    report = json.loads(missing.stdout)
    assert report["hypothesis"]["available"]
    assert report["verifications"] == []
    assert report["gaps"] == ["Missing verifications/"]
    assert "## Gaps\n\n- Missing verifications/" in run(tmp_path).stdout

    (tmp_path / "verifications").mkdir()
    empty = run(tmp_path, "--format", "json")
    assert empty.returncode == 0, empty.stderr
    assert json.loads(empty.stdout) == {**report, "gaps": []}


def test_failed_verification_scan_does_not_emit_an_empty_report(tmp_path):
    add_result(tmp_path)
    (tmp_path / "verifications").write_text("not a directory", encoding="utf-8")
    for args in [(), ("--format", "json")]:
        proc = run(tmp_path, *args)
        assert proc.returncode == 2
        assert "verifications" in proc.stderr
        assert "Traceback" not in proc.stderr
        assert proc.stdout == ""

"""Only synthetic manifests and local temporary files."""
import hashlib
import json
import os
import subprocess
import sys

import pytest

from test_validate import REPO, add_result, edit, repo  # noqa: F401

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")
RESULT = "results/RES-0001.yaml"
DATA = b"\x00\xff\r\n" * 300_000
SHA = hashlib.sha256(DATA).hexdigest()


def run(repo, items, code=1):
    add_result(repo)
    edit(repo, RESULT, lambda r: r["reproduction"].update(
        command="touch EXECUTED", artifacts=[{"path": p, "sha256": h} for p, h in items]
    ))
    result = subprocess.run(
        [sys.executable, str(REPO / "tools/verify_artifacts.py"), RESULT,
         "--artifact-root", "bundle"], cwd=repo, capture_output=True, text=True, timeout=10,
    )
    assert not (repo / "EXECUTED").exists()
    assert result.returncode == code, result.stderr
    if code == 2:
        assert "Traceback" not in result.stderr
        return
    report = json.loads(result.stdout)
    assert report["id"] == "RES-0001"
    assert report["all_match"] is (code == 0)
    return report["artifacts"]


def test_reads_raw_bytes_under_explicit_root(repo):
    (repo / "bundle/sub").mkdir(parents=True)
    (repo / "bundle/sub/data").write_bytes(DATA)
    rows = run(repo, [("sub/data", SHA)], 0)
    assert rows == [dict(path="sub/data", expected=SHA, actual=SHA, status="matches")]


def test_all_entries_including_conflicting_repeats(repo):
    (repo / "bundle").mkdir()
    (repo / "bundle/x").write_bytes(DATA)
    rows = run(repo, [("x", "0" * 64), ("absent", SHA), ("x", SHA)])
    assert [r["status"] for r in rows] == ["mismatch", "missing", "matches"]
    assert rows[0]["actual"] == SHA


def test_stays_inside_bundle_and_refuses_special_files(repo):
    root = repo / "bundle"
    root.mkdir()
    (repo / "outside").write_bytes(DATA)
    (root / "link").symlink_to(repo / "outside")
    (root / "up").symlink_to(repo, target_is_directory=True)
    os.mkfifo(root / "pipe")
    (root / "dir").mkdir()
    names = ["link", "up/outside", "pipe", "dir", "../outside",
             str(repo / "outside"), "C:/outside", r"..\outside", "dir/../x"]
    rows = run(repo, [(name, SHA) for name in names])
    assert len(rows) == len(names)
    assert all(r["status"] == "unreadable" and "actual" not in r for r in rows)


@pytest.mark.parametrize("suffix", ["/", "/."])
def test_result_directory_suffix_cannot_produce_a_match(repo, suffix):
    (repo / "bundle").mkdir()
    (repo / "bundle/x").write_bytes(DATA)
    run(repo, [("x", SHA)], 0)
    result = subprocess.run(
        [sys.executable, str(REPO / "tools/verify_artifacts.py"), RESULT + suffix,
         "--artifact-root", "bundle/"], cwd=repo, capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 2 and not result.stdout
    assert "result" in result.stderr and "Traceback" not in result.stderr


def test_empty_manifest_supplies_no_evidence(repo):
    (repo / "bundle").mkdir()
    assert run(repo, []) == []


def test_invalid_record_or_missing_root_is_input_error(repo):
    run(repo, [("x", SHA)], 2)
    (repo / "bundle").mkdir()
    run(repo, [("x", "bad")], 2)

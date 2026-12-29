"""Exercise the published CLI from outside the skill directory."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1] / "skills" / "revision-audit"
SCRIPT = ROOT / "scripts" / "revision.py"
BEFORE = ROOT / "examples" / "before.txt"
AFTER = ROOT / "examples" / "after.txt"


def run(*args, data=b"", code=0):
    proc = subprocess.run(
        [sys.executable, "-I", SCRIPT, *args], input=data, capture_output=True, timeout=10
    )
    assert proc.returncode == code, proc.stderr
    if code == 2:
        assert not proc.stdout
        assert b"Cannot verify input" in proc.stderr
        assert b"private" not in proc.stderr
    else:
        assert not proc.stderr
        return json.loads(proc.stdout)


def compare(receipt, path, code):
    return run("compare", "-", path, data=json.dumps(receipt).encode(), code=code)


@pytest.mark.parametrize("scope,outcome", [
    ([], "unspecified"), (["--lines", "1:1"], "matched"),
    (["--lines", "2:2"], "changed"), (["--lines", "1:2"], "changed"),
])
def test_whole_file_takes_precedence(scope, outcome):
    receipt = run("capture", BEFORE, *scope)
    assert compare(receipt, AFTER, 1) == {
        "file": "changed", "lines": outcome, "review_coverage": "unknown",
    }
    assert compare(receipt, BEFORE, 0) == {
        "file": "matched", "lines": "matched" if scope else "unspecified",
        "review_coverage": "unknown",
    }


def test_raw_bytes_and_receipt_on_disk(tmp_path):
    path = tmp_path / "private"
    path.write_bytes(b"private\r\n\xff")
    receipt = run("capture", path, "--lines", "1:1")
    assert "private" not in json.dumps(receipt)
    assert receipt["lines"]["sha256"] == hashlib.sha256(b"private\r\n").hexdigest()
    assert receipt["file"]["bytes"] == 10
    saved = tmp_path / "receipt.json"
    saved.write_text(json.dumps(receipt))
    path.write_bytes(b"private\n\xff")
    assert run("compare", saved, path, code=1)["lines"] == "changed"
    assert path.read_bytes() == b"private\n\xff"


def test_truncation_deletion_and_empty_file(tmp_path):
    path = tmp_path / "private"
    receipt = run("capture", BEFORE, "--lines", "2:2")
    compare(receipt, path, 2)
    path.write_bytes(b"")
    assert compare(receipt, path, 1)["lines"] == "unavailable"
    assert compare(run("capture", path), path, 0)["lines"] == "unspecified"
    run("capture", path, "--lines", "1:1", code=2)


@pytest.mark.parametrize("lines", ["0:1", "2:1", "1:3", "1", "-1:2", "1:"])
def test_invalid_or_absent_ranges(lines):
    run("capture", BEFORE, "--lines=" + lines, code=2)


def test_receipt_validation(tmp_path):
    receipt = run("capture", BEFORE, "--lines", "1:1")
    for key, value in [("schema", "v2"), ("path", "private"), ("file", []),
                       ("lines", {"first": 1}), ("lines", "private")]:
        compare({**receipt, key: value}, BEFORE, 2)
    for key, value in [("first", True), ("last", 100), ("first", 0),
                       ("sha256", "0" * 64), ("bytes", 1.0)]:
        compare({**receipt, "lines": {**receipt["lines"], key: value}}, BEFORE, 2)
    for key, value in [("bytes", True), ("bytes", -1), ("sha256", "g" * 64)]:
        compare({**receipt, "file": {**receipt["file"], key: value}}, AFTER, 2)
    valid = json.dumps(receipt).encode()
    for raw in [b'{"schema":"v0",' + valid[1:], b" " * 4096 + valid, b"{", b"\xff"]:
        run("compare", "-", BEFORE, data=raw, code=2)
    run("compare", tmp_path / "private", BEFORE, code=2)


def test_file_limits(tmp_path):
    path = tmp_path / "private"
    run("capture", tmp_path, code=2)
    path.write_bytes(b"x" * (8 * 1024 * 1024 + 1))
    run("capture", path, code=2)
    path.unlink()
    path.symlink_to(BEFORE)
    run("capture", path, code=2)

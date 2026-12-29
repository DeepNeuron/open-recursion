"""Offline tests for the independent-review skill and evidence trail adapter."""

import json
import subprocess
import sys

import pytest
import yaml

from test_validate import REPO, add_result, repo, verification, write


SKILL = REPO / "skills" / "independent-review"
SCRIPT = SKILL / "scripts" / "overlap.py"
EXAMPLE = SKILL / "examples" / "shared-run.json"


def run(raw=None):
    cmd = [sys.executable, "-I", str(SCRIPT)]
    if raw is None:
        cmd.append(str(EXAMPLE))
    return subprocess.run(cmd, input=raw, capture_output=True, text=True)


@pytest.fixture
def trail():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def test_discovery():
    start, metadata, _ = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
    assert not start
    header = yaml.safe_load(metadata)
    assert header["name"] == SKILL.name
    assert header["description"].strip()
    assert not header.get("metadata", {}).get("internal")


def test_shared_run_preserves_scope_and_dissent(trail):
    proc = run()
    assert proc.returncode == 0, proc.stderr
    assert "suite-b/run-17" not in proc.stdout
    report = json.loads(proc.stdout)
    assert report["records_scanned"] == 3
    assert report["repeated_references"] == [
        {"field": "ci_run", "records": ["VER-0001", "VER-0002"]}
    ]
    assert report["without_log_or_run"] == ["VER-0003"]
    assert trail["verifications"][2]["outcome"] == "disputes"


def test_real_trail_export(repo):
    from evidence_trail import trace

    add_result(repo)
    for i in (1, 2):
        vid = f"VER-{i:04}"
        row = verification(vid, "reviewer", "human-affiliated", method="reproduction")
        write(repo, f"verifications/{vid}.yaml", row)
    proc = run(json.dumps(trace(repo, "RES-0001")))
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["repeated_references"] == [
        {"field": field, "records": ["VER-0001", "VER-0002"]}
        for field in ("log_sha256", "verifier")
    ]


def test_no_transitive_credit_or_order_dependence(trail):
    a, b, c = trail["verifications"]
    c["verifier"] = b["verifier"]
    c["evidence"]["ci_run"] = a["verifier"]  # Same string, different field.
    for row in (a, b, c):
        row["target_sha256"] = "a" * 64  # A common target is expected.
    before = run(json.dumps(trail))
    trail["verifications"].reverse()
    assert before.stdout == run(json.dumps(trail)).stdout
    assert json.loads(before.stdout)["repeated_references"] == [
        {"field": "ci_run", "records": ["VER-0001", "VER-0002"]},
        {"field": "verifier", "records": ["VER-0002", "VER-0003"]},
    ]


@pytest.mark.parametrize("empty", [False, True])
def test_no_overlap_cannot_establish_independence(trail, empty):
    trail["gaps"] = ["Missing original log"]
    trail["verifications"][0]["evidence"]["ci_run"] = "other"
    if empty:
        trail["verifications"] = []
    result = json.loads(run(json.dumps(trail)).stdout)
    assert result["repeated_references"] == []
    assert result["reported_gap_count"] == 1
    assert result["records_scanned"] == (0 if empty else 3)
    assert "unverified" in result["limit"]


@pytest.mark.parametrize("bad", [
    {"id": "VER-0002"}, {"id": " "}, {"verifier": None}, {"evidence": []},
    {"evidence": {"ci_run": " "}}, {"evidence": {"log_sha256": "bad"}},
])
def test_invalid_record_rejects_entire_input(trail, bad):
    trail["verifications"][-1].update(bad)
    proc = run(json.dumps(trail))
    assert proc.returncode == 2
    assert not proc.stdout


@pytest.mark.parametrize("raw", ["{", "null", "{}", "[]", '{"result": {}, "result": {}}'])
def test_reject_bad_input(raw):
    proc = run(raw)
    assert proc.returncode == 2
    assert not proc.stdout

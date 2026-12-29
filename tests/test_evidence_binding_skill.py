"""Offline regression tests for the retry example from Agent Skills discussion #739."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml


SKILL = Path(__file__).resolve().parents[1] / "skills" / "evidence-binding"
SCRIPT = SKILL / "scripts" / "check_binding.py"
CLAIM = SKILL / "examples" / "claim.json"
EVENTS = SKILL / "examples" / "retries.json"


@pytest.fixture
def rows():
    return json.loads(EVENTS.read_text(encoding="utf8"))


def run(data, *args, code=1, claim=CLAIM):
    cmd = [sys.executable, "-I", SCRIPT, claim]
    if data is None:
        cmd.append(EVENTS)
    elif not isinstance(data, bytes):
        data = json.dumps(data).encode()
    proc = subprocess.run([*cmd, *args], input=data, capture_output=True, timeout=10)
    assert proc.returncode == code, proc.stderr
    if code == 2:
        assert not proc.stdout
        assert b"Traceback" not in proc.stderr
        assert b"private" not in proc.stderr
        return
    assert not proc.stderr
    return json.loads(proc.stdout)


def test_installable_skill():
    start, raw, _ = (SKILL / "SKILL.md").read_text(encoding="utf8").split("---", 2)
    assert not start
    meta = yaml.safe_load(raw)
    assert meta["name"] == SKILL.name
    assert meta["license"] == "Apache-2.0"
    assert meta["description"].strip()


def test_exact_counterexample_from_discussion_739(rows):
    # https://github.com/agentskills/agentskills/discussions/739#discussioncomment-20750489
    stdout = "\n".join(
        f"{r['attempt']} status={r['fields']['status']} total={r['fields']['total']} items"
        for r in rows
    )
    assert stdout == "A status=ready total=30 items\nB status=failed total=3 items"
    assert all(literal in stdout for literal in ("B", "status=ready", "total=3 items"))
    assert run(None, "--attempt", "B") == {
        "result": "mismatch", "mode": "specific",
        "checks": [{"final_rows": [2], "result": "mismatch"}],
    }
    assert run(None, "--any-attempt")["result"] == "mismatch"


def test_only_a_qualifies(rows):
    rows[0]["fields"]["total"] = 3
    rows[1]["fields"]["total"] = 30
    assert run(rows, "--attempt", "B")["result"] == "mismatch"
    assert run(rows, "--attempt", "A", code=0)["result"] == "matched"
    assert run(rows, "--any-attempt", code=0)["checks"][0]["final_rows"] == [1]


def test_only_b_qualifies(rows):
    rows[1]["fields"]["status"] = "ready"
    for flags in (("--attempt", "B"), ("--any-attempt",)):
        report = run(rows, *flags, code=0)
        assert report["checks"][-1] == {"final_rows": [2], "result": "matched"}


@pytest.mark.parametrize("key", ["run", "revision", "entity"])
def test_reused_attempt_id_does_not_cross_scope(rows, key):
    other = deepcopy(rows[1])
    other["scope"][key] = "other"
    other["fields"]["status"] = "ready"
    for flags in (("--attempt", "B"), ("--any-attempt",)):
        assert run([other, *rows], *flags)["result"] == "mismatch"
        assert run([other], *flags)["result"] == "unresolved"


@pytest.mark.parametrize("conflicting", [True, False])
@pytest.mark.parametrize("reverse", [True, False])
def test_duplicate_finals_fail_even_when_identical(rows, conflicting, reverse):
    second = deepcopy(rows[1])
    second["fields"]["status"] = "ready"
    if not conflicting:
        rows[1]["fields"]["status"] = "ready"
    events = [rows[1], second]
    if reverse:
        events.reverse()
    for flags in (("--attempt", "B"), ("--any-attempt",)):
        report = run(events, *flags)
        assert report["result"] == "unresolved"
        assert report["checks"] == [{"final_rows": [1, 2], "result": "ambiguous_final"}]


def test_ambiguous_b_does_not_cancel_a_unique_witness(rows):
    rows[0]["fields"]["total"] = 3
    report = run([*rows, rows[1]], "--any-attempt", code=0)
    assert [c["result"] for c in report["checks"]] == ["matched", "ambiguous_final"]


def test_progress_cannot_supply_final_fields_or_replace_final(rows):
    progress = deepcopy(rows[1])
    progress.update(phase="progress", fields={"status": "ready", "total": 3})
    assert run([progress], "--attempt", "B")["checks"][0]["result"] == "missing_final"
    assert run([*rows, progress], "--attempt", "B")["result"] == "mismatch"
    del rows[1]["fields"]["status"]
    check = run([progress, *rows], "--attempt", "B")["checks"][0]
    assert check == {"final_rows": [3], "result": "incomplete_final"}


def test_missing_attempt_or_empty_run(rows):
    assert run(rows, "--attempt", "absent")["result"] == "unresolved"
    assert run([], "--any-attempt")["result"] == "unresolved"


@pytest.mark.parametrize("total", ["3", 30, True])
def test_exact_type_and_value(rows, total):
    rows[1]["fields"] = {"status": "ready", "total": total}
    assert run(rows, "--attempt", "B")["result"] == "mismatch"


def test_custom_predicate_bool_vs_integer_and_redaction(tmp_path, rows):
    claim = tmp_path / "custom.json"
    claim.write_text(json.dumps({"scope": rows[0]["scope"], "expect": {"count": 1}}))
    rows[0]["fields"] = {"count": True, "note": "private"}
    assert run(rows, "--attempt", "A", claim=claim)["result"] == "mismatch"
    rows[0]["fields"]["count"] = 1
    report = run(rows, "--attempt", "A", claim=claim, code=0)
    assert "private" not in json.dumps(report)


@pytest.mark.parametrize("bad", [None, [], {}, 3.0])
def test_malformed_event_after_valid_witness_rejects_input(rows, bad):
    rows[0]["fields"]["total"] = 3
    rows[1]["fields"]["total"] = bad
    run(rows, "--any-attempt", code=2)


@pytest.mark.parametrize("raw", [b'{"x":1}', b'[{"private":1,"private":2}]',
                                  b"\xff", b"[" * 2000, b" " * (1024 * 1024) + b"[]"])
def test_invalid_json_or_shape(raw):
    run(raw, "--any-attempt", code=2)


def test_ambiguous_or_empty_predicate_fails_closed(tmp_path, rows):
    claim = tmp_path / "bad.json"
    for fields in ('{}', '{"total":30,"total":3}'):
        scope = json.dumps(rows[0]["scope"])
        claim.write_text('{"scope":' + scope + ',"expect":' + fields + '}')
        run(rows, "--attempt", "B", code=2, claim=claim)


def test_requires_one_explicit_mode(rows):
    run(rows, code=2)
    run(rows, "--attempt", "B", "--any-attempt", code=2)
    run(rows, "--attempt", " B", code=2)

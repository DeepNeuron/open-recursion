"""Exercise the published planning example without a model or network."""

import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml


SKILL = Path(__file__).resolve().parents[1] / "skills" / "generative-evidence"
SCRIPT = SKILL / "scripts" / "compare_checks.py"
EXAMPLE = SKILL / "examples" / "missing-run.json"


@pytest.fixture
def plan():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def run(raw=None, *, invalid=False):
    args = [sys.executable, "-I", SCRIPT]
    if raw is None:
        args.append(EXAMPLE)
    proc = subprocess.run(args, input=raw, capture_output=True, timeout=10)
    if invalid:
        assert proc.returncode == 2
        assert not proc.stdout
        assert b"private" not in proc.stderr
        assert b"Traceback" not in proc.stderr
    else:
        assert proc.returncode == 0, proc.stderr
        assert not proc.stderr
        return json.loads(proc.stdout)


def paths(plan):
    return run(json.dumps(plan).encode())["checks"]


def test_skill_discovery():
    start, header, _ = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
    assert not start
    meta = yaml.safe_load(header)
    assert meta["name"] == SKILL.name
    assert meta["license"] == "Apache-2.0"
    assert meta["description"].strip()


def test_example_predicts_branches_without_selecting_one(plan):
    report = run()
    assert "Hypothetical" in report["scope"]
    assert set(report) == {"scope", "checks"}
    checks = report["checks"]
    assert checks == paths(plan)
    assert checks["dashboard_reread"]["blank"]["rules_out_actions"] == []
    assert checks["start_ledger"]["no_start"]["possible_actions"] == ["inspect_dispatch"]
    assert checks["start_ledger"]["started"] == {
        "compatible": ["report_omission", "stopped_early"],
        "possible_actions": ["inspect_reporting", "inspect_worker"],
        "rules_out_actions": ["inspect_dispatch"],
    }
    assert checks["worker_terminal_log"]["committed"]["possible_actions"] == [
        "inspect_reporting"
    ]


def test_overlapping_predictions_do_not_force_a_choice(plan):
    plan["checks"]["start_ledger"]["never_started"].append("started")
    branch = paths(plan)["start_ledger"]["started"]
    assert branch["compatible"] == sorted(plan["actions"])
    assert branch["rules_out_actions"] == []


def test_excluding_one_cause_does_not_exclude_a_shared_action(plan):
    plan["actions"]["never_started"] = "inspect_worker"
    branch = paths(plan)["start_ledger"]["started"]
    assert "never_started" not in branch["compatible"]
    assert branch["rules_out_actions"] == []
    assert branch["possible_actions"] == ["inspect_reporting", "inspect_worker"]


def test_distinct_diagnoses_can_have_no_decision_value(plan):
    plan["actions"] = dict.fromkeys(plan["actions"], "hold")
    for check in paths(plan).values():
        for branch in check.values():
            assert branch["possible_actions"] == ["hold"]
            assert branch["rules_out_actions"] == []


def test_incomplete_predictions_cannot_silently_eliminate_a_cause(plan):
    del plan["checks"]["worker_terminal_log"]["never_started"]
    run(json.dumps(plan).encode(), invalid=True)


@pytest.mark.parametrize("values", [
    [], [None], [1], [True], [{}], "started", ["started", "started"], [""],
    ["private/path"], ["a" * 49], ["o" + str(i) for i in range(17)],
])
def test_bad_predictions_fail_the_entire_plan(plan, values):
    plan["checks"]["worker_terminal_log"]["never_started"] = values
    run(json.dumps(plan).encode(), invalid=True)


@pytest.mark.parametrize("raw", [
    b"{", b"[]", b"\xff", b" " * 65537, b"[" * 3000,
    b'{"actions":{"a":"x","b":"y"},"checks":{"c":{"a":["s"],"a":["t"],"b":["u"]}}}',
    b'{"actions":{"a":"x","b":"y"},"checks":{}}',
    b'{"actions":{"a":"x"},"checks":{"c":{"a":["s"]}}}',
])
def test_malformed_input(raw):
    run(raw, invalid=True)


def test_observed_result_field_is_rejected(plan):
    plan["observed"] = "started"
    run(json.dumps(plan).encode(), invalid=True)

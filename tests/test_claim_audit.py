"""Exercise the skill's public CLI without importing from the checkout."""

import json
from pathlib import Path
import subprocess
import sys

import pytest
import yaml


SKILL = Path(__file__).resolve().parents[1] / "skills" / "claim-audit"
CHECKER = SKILL / "scripts" / "check_rates.py"
EXAMPLES = SKILL / "examples" / "rates.json"


def run(raw=None):
    command = [sys.executable, "-I", str(CHECKER)]
    if raw is None:
        command.append(str(EXAMPLES))
    return subprocess.run(command, input=raw, capture_output=True, text=True)


@pytest.fixture
def control():
    return json.loads(EXAMPLES.read_text(encoding="utf-8"))[-1]


def test_skill_discovery_fields():
    start, metadata, _ = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
    assert start == ""
    header = yaml.safe_load(metadata)
    assert header["name"] == SKILL.name
    assert header["description"].strip()
    assert not header.get("metadata", {}).get("internal")


def test_challenge_and_control():
    proc = run()
    assert proc.returncode == 0, proc.stderr
    assert [(r["id"], r["arithmetic"], r["bounds"]) for r in json.loads(proc.stdout)] == [
        ("units", "mismatch", ["20", "20"]),
        ("exclusions", "mismatch", ["12", "12"]),
        ("missing", "unresolved", ["20", "60"]),
        ("control", "match", ["40", "40"]),
    ]


@pytest.mark.parametrize("unit,change,expected,limits", [
    ("relative_percent", 0, "unresolved", ["-200/3", "0"]),
    ("relative_percent", -67, "mismatch", ["-200/3", "0"]),
    ("percentage_points", 26, "mismatch", ["-50", "0"]),
])
def test_unknowns_in_both_groups(control, unit, change, expected, limits):
    control["baseline"].update(successes=50, unknown=25)
    control["candidate"].update(successes=25, unknown=25)
    control.update(unit=unit, change=change)
    proc = run(json.dumps([control]))
    result, = json.loads(proc.stdout)
    assert result["arithmetic"] == expected
    assert result["bounds"] == limits


@pytest.mark.parametrize("unknown", [0, 10])
def test_zero_baseline_cannot_establish_relative_improvement(control, unknown):
    control["baseline"].update(successes=0, unknown=unknown)
    result, = json.loads(run(json.dumps([control])).stdout)
    assert result["arithmetic"] == "unresolved"
    assert "baseline" in result["reason"]


def test_exact_fraction_and_decrease(control):
    control["baseline"].update(successes=3, trials=4)
    control["candidate"].update(successes=1, trials=2)
    control["change"] = -33
    result, = json.loads(run(json.dumps([control])).stdout)
    assert result["bounds"] == ["-100/3", "-100/3"]
    assert result["arithmetic"] == "mismatch"


@pytest.mark.parametrize("bad", [
    {"trials": 0}, {"successes": True}, {"unknown": -1}, {"successes": 1.5},
    {"successes": 99, "unknown": 2}, {"failures": 0},
])
def test_invalid_counts_reject_entire_batch(control, bad):
    invalid = dict(control, id="bad", candidate={**control["candidate"], **bad})
    proc = run(json.dumps([control, invalid]))
    assert proc.returncode == 2
    assert not proc.stdout


@pytest.mark.parametrize("bad", [
    {"id": " "}, {"claim": None}, {"unit": "percent"}, {"source": ""},
    {"change": True}, {"change": 40.0},
])
def test_invalid_metadata(control, bad):
    proc = run(json.dumps([{**control, **bad}]))
    assert proc.returncode == 2
    assert not proc.stdout


def test_ambiguous_or_empty_input(control):
    for raw in ("[]", "{", json.dumps([control, control]),
                json.dumps([control]).replace('"trials":', '"trials": 1, "trials":')):
        proc = run(raw)
        assert proc.returncode == 2
        assert not proc.stdout

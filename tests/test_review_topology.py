"""Offline checks on the declared review graph comparator."""

import json
from pathlib import Path
import subprocess
import sys

import pytest


SKILL = Path(__file__).resolve().parents[1] / "skills/independent-review"
COMMAND = [sys.executable, "-I", str(SKILL / "scripts/topology.py")]
EXAMPLE = SKILL / "examples/topology.json"


@pytest.fixture
def pair():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def compare(pair):
    raw = subprocess.check_output(COMMAND, input=json.dumps(pair), text=True)
    return json.loads(raw)


def test_same_structure_separate_executions_shared_scorer(pair):
    report = compare(pair)
    assert report == json.loads(subprocess.check_output([*COMMAND, str(EXAMPLE)]))
    assert report["intersection"] == report["union"] == 3
    assert report["similarity"] == 1 and report["distance"] == 0
    assert report["shared_declared_sources"] == [{"kind": "scorer", "ref": "dashboard/v1"}]
    pair["left"]["nodes"]["code"]["ref"] = "other/v2"
    separate = compare(pair)
    assert separate["similarity"] == 1 and not separate["shared_declared_sources"]


def test_partial_overlap_is_symmetric_and_explainable(pair):
    pair["right"]["nodes"]["program"]["kind"] = "plan"
    forward = compare(pair)
    reverse = compare(dict(left=pair["right"], right=pair["left"]))
    for report in (forward, reverse):
        assert report["intersection"] == 2 and report["union"] == 4
        assert report["similarity"] == report["distance"] == 0.5
        assert report["shared_declared_sources"] == []
        assert sum(min(f["left"], f["right"]) for f in report["features"]) == 2


def test_disjoint_profiles_can_reuse_the_same_run(pair):
    pair["right"]["nodes"] = {
        "x": {"kind": "run", "ref": "suite-b/run-17"},
        "y": {"kind": "inspect", "inputs": ["x"]},
        "z": {"kind": "verdict", "inputs": ["y"]},
    }
    report = compare(pair)
    assert report["distance"] == 1
    assert report["shared_declared_sources"] == [{"kind": "run", "ref": "suite-b/run-17"}]


def test_counts_preserve_repeated_edges(pair):
    left = pair["left"]["nodes"]
    left["code"] = {"kind": "run", "ref": "another"}
    report = compare(pair)
    assert report["intersection"] == 2 and report["union"] == 4
    assert any(f["left"] == 2 and f["right"] == 1 for f in report["features"])


def test_branching_changes_the_profile_with_same_kinds(pair):
    # Same roles and edge count, different wiring.
    nodes = pair["right"]["nodes"]
    nodes["count"]["inputs"] = ["records"]
    nodes["result"]["inputs"].append("program")
    report = compare(pair)
    assert report["distance"] == 1 and report["union"] == 6


@pytest.mark.parametrize("empty", [True, False])
def test_incomplete_is_never_scored(pair, empty):
    pair["left"]["complete"] = False
    if empty:
        pair["left"]["nodes"] = {}
    report = compare(pair)
    assert report["status"] == "insufficient"
    assert report["similarity"] is report["distance"] is None


@pytest.mark.parametrize("case", [
    "cycle", "unused", "missing", "repeated", "duplicate-source", "bad-kind",
    "empty", "bad-flag", "duplicate-key", "mismatch", "same-id", "no-verdict",
    "extra", "bad-ref", "two-verdicts",
])
def test_malformed_inputs_fail_without_a_score(pair, case):
    left = pair["left"]
    nodes = left["nodes"]
    if case == "cycle":
        nodes["rate"]["inputs"].append("answer")
    elif case == "unused":
        nodes["orphan"] = {"kind": "log", "ref": "log-1"}
    elif case == "missing":
        nodes["rate"]["inputs"].append("gone")
    elif case == "repeated":
        nodes["rate"]["inputs"].append("batch")
    elif case == "duplicate-source":
        nodes["code"] = nodes["batch"]
    elif case == "bad-kind":
        nodes["rate"]["kind"] = "unknown"
    elif case == "empty":
        left["nodes"] = {}
    elif case == "bad-flag":
        left["complete"] = 1
    elif case == "mismatch":
        left["target"] = "synthetic-gain@v2"
    elif case == "same-id":
        left["id"] = pair["right"]["id"]
    elif case == "no-verdict":
        nodes["answer"]["kind"] = "inspect"
    elif case == "extra":
        nodes["batch"]["inputs"] = []
    elif case == "bad-ref":
        nodes["code"]["ref"] = " "
    elif case == "two-verdicts":
        nodes["rate"]["kind"] = "verdict"
    raw = json.dumps(pair)
    if case == "duplicate-key":
        raw = raw.replace('"complete": true', '"complete": false, "complete": true')
    result = subprocess.run(COMMAND, input=raw, text=True, capture_output=True)
    assert result.returncode == 2 and not result.stdout and "Traceback" not in result.stderr


def test_local_profile_collision_preserves_warning(pair):
    # Swapping the two sources changes which path reaches the calculation.
    # The two inspect nodes have identical degrees, so the local counts collide.
    for side, first, second in (("left", "run", "plan"), ("right", "plan", "run")):
        pair[side]["nodes"] = {
            "run": {"kind": "run", "ref": "batch"},
            "plan": {"kind": "plan", "ref": "rule"},
            "a": {"kind": "inspect", "inputs": [first]},
            "b": {"kind": "inspect", "inputs": [second]},
            "rate": {"kind": "calculate", "inputs": ["a"]},
            "decision": {"kind": "verdict", "inputs": ["rate", "b"]},
        }
    report = compare(pair)
    assert report["distance"] == 0
    assert "unverified" in report["limit"]

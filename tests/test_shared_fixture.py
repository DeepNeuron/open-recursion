"""Check the shared fixture example through both public skill CLIs."""

import json
from pathlib import Path
import subprocess
import sys

import pytest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
REVIEW = SKILLS / "independent-review"
EXAMPLE = REVIEW / "examples/shared_fixture.py"


def read(script, *args, data=None):
    return json.loads(subprocess.check_output(
        [sys.executable, "-I", str(script), *args], text=True,
        input=json.dumps(data) if data is not None else None,
    ))


def test_distinct_runs_share_the_builder():
    pair = read(EXAMPLE, "pair")
    coverage = read(EXAMPLE, "coverage")
    assert [side["nodes"]["run"]["ref"] for side in pair.values()] == [
        run["run"] for run in coverage["runs"]
    ] == ["run-A", "run-B"]
    shared = [{"kind": "artifact", "ref": "completed-only/v1"}]
    assert all(run["builder"] == shared[0]["ref"] for run in coverage["runs"])
    tool = REVIEW / "scripts/topology.py"
    assert read(tool, data=pair)["shared_declared_sources"] == shared
    pair["right"]["nodes"]["builder"]["ref"] = "different/v2"
    assert read(tool, data=pair)["shared_declared_sources"] == []


@pytest.mark.parametrize("index,omitted", [(0, ["case-09", "case-10"]),
                                           (1, ["case-03", "case-07"])])
def test_check_assignment_before_accepting_gain(index, omitted):
    coverage = read(EXAMPLE, "coverage")
    assigned = coverage["assigned"]
    run = coverage["runs"][index]
    assert len(set(assigned)) == len(assigned) == 10
    assert set(run["outcomes"]) == set(assigned)
    assert len(set(run["scored"])) == len(run["scored"]) == 8
    assert sorted(set(assigned) - set(run["scored"])) == run["omitted"] == omitted
    assert all(run["outcomes"][case] == "timeout" for case in omitted)
    assert all(run["outcomes"][case] == "pass" for case in run["scored"])

    rows = read(EXAMPLE, "rates")
    assert len(rows) == 6
    report = read(SKILLS / "claim-audit/scripts/check_rates.py", data=rows)
    checked = [r for r in report if r["id"].startswith(run["run"] + "/")]
    assert [(r["id"], r["arithmetic"], r["bounds"]) for r in checked] == [
        (run["run"] + "/export", "match", ["20", "20"]),
        (run["run"] + "/plan", "mismatch", ["0", "0"]),
        (run["run"] + "/unknown", "unresolved", ["0", "20"]),
    ]
    assert checked[-1]["required_unknown_successes"] == 2

import pytest

from test_validate import add_result, edit, prov, repo, verification, write
from validate import load_yaml, record_digest
import evidence_trail
from reproduction_checklist import report


def test_checklist(repo):
    add_result(repo)
    marker = repo / "should-not-exist"
    edit(repo, "results/RES-0001.yaml",
         lambda r: r["reproduction"].update(command=f"touch {marker}"))
    out = report("RES-0001", repo)
    assert not marker.exists()
    assert not out["holds"]
    assert all(not t["done"] for t in out["tasks"])
    assert {"path": "out.csv", "sha256": "a" * 64} in [t["recorded"] for t in out["tasks"]]


def test_conflicting_artifacts_keep_all_tasks_and_existing_holds(repo):
    add_result(repo, risk_class="consequential")
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    original = report("RES-0001", repo)
    artifacts = [
        {"path": "out.csv", "sha256": "a" * 64},
        {"path": "other.csv", "sha256": "b" * 64},
        {"path": "out.csv", "sha256": "b" * 64},
        {"path": "out.csv", "sha256": "c" * 64},
        {"path": "other.csv", "sha256": "c" * 64},
    ]
    edit(repo, "results/RES-0001.yaml",
         lambda r: r["reproduction"].update(artifacts=artifacts))
    out = report("RES-0001", repo)
    assert len(out["holds"]) == 4
    assert out["holds"][:2] == original["holds"]
    first, second = out["holds"][2:]
    assert "out.csv" in first and "[0]" in first and "[2]" in first
    assert "other.csv" in second and "[1]" in second and "[4]" in second
    assert [t["recorded"] for t in out["tasks"] if t["recorded"] in artifacts] == artifacts
    assert all(not t["done"] for t in out["tasks"])


def test_equal_repeats_and_distinct_literal_paths_do_not_conflict(repo):
    add_result(repo)
    artifacts = [
        {"path": "out.csv", "sha256": "a" * 64},
        {"path": "out.csv ", "sha256": "b" * 64},
        {"path": "out.csv", "sha256": "a" * 64},
    ]
    edit(repo, "results/RES-0001.yaml",
         lambda r: r["reproduction"].update(artifacts=artifacts))
    out = report("RES-0001", repo)
    assert out["holds"] == []
    assert [t["recorded"] for t in out["tasks"] if t["recorded"] in artifacts] == artifacts


def test_holds_and_missing_plan(repo):
    add_result(repo, risk_class="consequential")
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    assert len(report("RES-0001", repo)["holds"]) == 2
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(prereg="PRE-9999"))
    with pytest.raises(ValueError):
        report("RES-0001", repo)


def test_checklist_identifies_the_linked_hypothesis_and_plan(repo):
    add_result(repo)
    plan = repo / "prereg/PRE-0001.yaml"
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(hypothesis="H-9011"))
    hypothesis = {
        "id": "H-9011", "class": "scientific-hypothesis", "status": "proposed",
        "statement": "The error rate is below 10%.", "falsification_criteria": [],
        "provenance": prov("claude"),
    }
    write(repo, "hypotheses/H-9011.yaml", hypothesis)

    def linked():
        out = report("RES-0001", repo)
        assert out["plan"] == "PRE-0001" and not out["holds"]
        task, = [t for t in out["tasks"] if isinstance(t["recorded"], dict)
                 and "hypothesis" in t["recorded"]]
        assert task["done"] is False
        return task["recorded"]

    initial = linked()
    assert initial["preregistration"] == {"id": "PRE-0001", "digest": record_digest(load_yaml(plan))}
    assert initial["hypothesis"] == {
        "id": "H-9011", "status": "proposed", "statement": hypothesis["statement"],
        "falsification_criteria": [], "digest": record_digest(hypothesis),
    }

    criteria = ["At least 10% errors.", "More than 20 missing values."]
    hypothesis["falsification_criteria"] = criteria
    write(repo, "hypotheses/H-9011.yaml", hypothesis)
    changed = linked()
    assert changed["preregistration"] == initial["preregistration"]
    assert changed["hypothesis"]["falsification_criteria"] == criteria
    assert changed["hypothesis"]["digest"] != initial["hypothesis"]["digest"]

    edit(repo, "hypotheses/H-9011.yaml", lambda h: h.update(status="abandoned"))
    assert linked()["hypothesis"] == dict(changed["hypothesis"], status="abandoned")

    write(repo, "hypotheses/H-9012.yaml", dict(hypothesis, id="H-9012"))
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(hypothesis="H-9012"))
    redirected = linked()
    assert redirected["hypothesis"]["id"] == "H-9012"
    assert redirected["preregistration"]["digest"] != initial["preregistration"]["digest"]


def test_checklist_uses_the_records_read_for_the_trail(repo, monkeypatch):
    add_result(repo)
    result = repo / "results/RES-0001.yaml"
    reported = result.read_bytes()
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong sample"))
    held = report("RES-0001", repo)
    assert held["holds"] and held["retraction_reason"] == "Wrong sample"

    # Restore a different version after the trail reads the result.
    read = evidence_trail.load_yaml

    def restore_after_read(path):
        data = read(path)
        if path == result:
            result.write_bytes(reported)
        return data

    monkeypatch.setattr(evidence_trail, "load_yaml", restore_after_read)
    assert report("RES-0001", repo) == held
    assert result.read_bytes() == reported
    assert not report("RES-0001", repo)["holds"]


def test_compare_direct_verifications_after_recording_findings(repo):
    add_result(repo)
    original = report("RES-0001", repo)
    other = verification("VER-0002", "reviewer", "human-affiliated", target="PRE-0001")
    write(repo, "verifications/VER-0002.yaml", other)
    assert report("RES-0001", repo) == original

    pin = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    dispute = verification("VER-0003", "outsider", "human-external", "reproduction")
    write(repo, "verifications/VER-0003.yaml",
          dict(dispute, target_sha256=pin, outcome="disputes", findings="Wrong sign"))
    write(repo, "verifications/VER-0001.yaml",
          verification("VER-0001", "reviewer", "human-affiliated"))
    out = report("RES-0001", repo)
    assert dict(out, tasks=out["tasks"][:-1]) == original
    comparison = out["tasks"][-1]
    assert comparison["done"] is False
    assert comparison["recorded"] == {"verifications": [
        {"id": "VER-0001", "path": "verifications/VER-0001.yaml", "pin_status": "unpinned"},
        {"id": "VER-0003", "path": "verifications/VER-0003.yaml", "pin_status": "matches"},
    ]}

    # A different judgment should not reveal itself through the checklist.
    edit(repo, "verifications/VER-0003.yaml",
         lambda v: v.update(outcome="confirms", findings="Correct sign"))
    assert report("RES-0001", repo) == out


def test_single_historical_verification_preserves_retraction_hold(repo):
    add_result(repo)
    pin = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    original = report("RES-0001", repo)
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, "verifications/VER-0001.yaml",
          dict(review, outcome="unable-to-verify", target_sha256=pin))
    out = report("RES-0001", repo)
    assert out["holds"] == original["holds"] and out["holds"]
    assert out["tasks"][-1]["recorded"] == {"verifications": [
        {"id": "VER-0001", "path": "verifications/VER-0001.yaml", "pin_status": "historical"},
    ]}

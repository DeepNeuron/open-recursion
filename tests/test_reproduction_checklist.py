import pytest

from test_validate import add_result, edit, prov, repo, verification, write
from validate import load_yaml, record_digest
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

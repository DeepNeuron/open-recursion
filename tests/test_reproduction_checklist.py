import pytest

from test_validate import add_result, edit, repo, verification, write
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

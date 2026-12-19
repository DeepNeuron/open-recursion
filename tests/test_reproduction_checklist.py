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


def test_holds_and_missing_plan(repo):
    add_result(repo, risk_class="consequential")
    edit(repo, "prereg/PRE-0001.yaml", lambda p: p.update(authorization="AUTH-0001"))
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    assert len(report("RES-0001", repo)["holds"]) == 2
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(prereg="PRE-9999"))
    with pytest.raises(ValueError):
        report("RES-0001", repo)

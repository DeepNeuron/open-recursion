import pytest

from test_validate import add_result, edit, repo, verification, write
from verification_map import report


def test_scope(repo):
    from test_validate import load_yaml, record_digest

    add_result(repo)
    row = verification("VER-0001", "reviewer", "human-affiliated")
    row.update(checked=["completeness", "provenance"], outcome="disputes",
               target_sha256=record_digest(load_yaml(repo / "results/RES-0001.yaml")))
    write(repo, "verifications/VER-0001.yaml", row)
    out = report("RES-0001", repo)
    assert out["no_declared_check"] == out["no_matching_pin"] == ["semantic-correctness"]
    assert out["by_aspect"]["completeness"][0]["outcome"] == "disputes"
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(summary="Different"))
    assert "provenance" in report("RES-0001", repo)["no_matching_pin"]


def test_unknown(repo):
    with pytest.raises(ValueError):
        report("RES-9999", repo)

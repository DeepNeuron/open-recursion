import pytest

from test_validate import add_result, edit, repo, verification, write
from evidence_diff import report


def test_diff(repo, tmp_path_factory):
    import shutil

    add_result(repo)
    after = shutil.copytree(repo, tmp_path_factory.mktemp("new") / "tree")
    assert not report("RES-0001", repo, after)["changes"]
    edit(after, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    for vid, outcome in [("VER-0001", "confirms"), ("VER-0002", "disputes")]:
        row = verification(vid, "reviewer", "human-affiliated")
        write(after, f"verifications/{vid}.yaml", dict(row, outcome=outcome))
    diff = report("RES-0001", repo, after)
    assert diff["mixed_recorded_outcomes"] == {"before": False, "after": True}
    assert diff["changes"][0]["after"]["status"] == "retracted"
    assert diff["changes"][1]["before"] is None
    assert report("RES-0001", after, repo)["changes"][1]["after"] is None


def test_missing(repo):
    with pytest.raises(ValueError):
        report("RES-9999", repo, repo)

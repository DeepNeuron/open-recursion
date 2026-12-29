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


@pytest.mark.parametrize("args", [("","."), (".","")])
def test_cli_rejects_ambiguous_paths(args):
    import subprocess
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parents[1] / "tools/evidence_diff.py"
    proc = subprocess.run([sys.executable, str(script), "RES-0001", *args],
                          capture_output=True, text=True)
    assert proc.returncode == 2
    assert not proc.stdout

def test_failed_listing_is_not_empty(repo, monkeypatch):
    from pathlib import Path

    add_result(repo)
    iterdir = Path.iterdir

    def deny(path):
        if path == repo / "verifications":
            raise PermissionError("cannot list verifications")
        return iterdir(path)

    assert report("RES-0001", repo, repo)
    monkeypatch.setattr(Path, "iterdir", deny)
    with pytest.raises(PermissionError, match="cannot list verifications"):
        report("RES-0001", repo, repo)

def test_snapshot_does_not_reopen_review(repo, monkeypatch):
    import evidence_trail
    from evidence_diff import snapshot
    from validate import record_digest

    add_result(repo)
    row = dict(verification("VER-0001", "reviewer", "human-affiliated"), outcome="disputes")
    write(repo, "verifications/VER-0001.yaml", row)
    load_yaml = evidence_trail.load_yaml

    def change_after_read(path):
        data = load_yaml(path)
        if path.name == "VER-0001.yaml":
            write(repo, "verifications/VER-0001.yaml", dict(row, outcome="confirms"))
        return data

    monkeypatch.setattr(evidence_trail, "load_yaml", change_after_read)
    review = snapshot(repo, "RES-0001")[0]["VER-0001"]
    assert review["outcome"] == "disputes"
    assert review["digest"] == record_digest(row)


def test_cli_rejects_disappearing_review_directory(repo, tmp_path_factory, monkeypatch, capsys):
    import shutil
    import sys
    from pathlib import Path

    from evidence_diff import main

    add_result(repo)
    row = dict(verification("VER-0001", "reviewer", "human-affiliated"), outcome="disputes")
    write(repo, "verifications/VER-0001.yaml", row)
    after = shutil.copytree(repo, tmp_path_factory.mktemp("after") / "tree")
    assert report("RES-0001", repo, after)["changes"] == []
    directory = after / "verifications"
    iterdir = Path.iterdir

    def disappear(path):
        if path == directory:
            path.rename(after / "moved")
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", disappear)
    monkeypatch.setattr(sys, "argv", ["evidence_diff", "RES-0001", str(repo), str(after)])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert "verifications" in captured.err

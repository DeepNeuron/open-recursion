import pytest

from test_validate import add_result, edit, repo, verification, write
from research_graph import report


def test_scope(repo):
    from test_validate import load_yaml

    add_result(repo)
    data = load_yaml(repo / "results/RES-0001.yaml")
    write(repo, "results/RES-0002.yaml", dict(data, id="RES-0002"))
    edit(repo, "results/RES-0001.yaml",
         lambda r: r.update(status="retracted", retraction_reason="Wrong units"))
    row = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, "verifications/VER-0001.yaml", dict(row, outcome="disputes"))
    result = report("RES-0001", repo)
    assert result["upstream"] == ["H-0001", "PRE-0001"]
    assert result["downstream"] == ["VER-0001"]
    assert result["nodes"]["RES-0001"]["status"] == "retracted"
    assert result["nodes"]["VER-0001"]["outcome"] == "disputes"
    assert "RES-0002" not in result["nodes"]
    assert "RES-0002" in report("H-0001", repo)["downstream"]


def test_missing(repo):
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(prereg="PRE-9999"))
    assert report("RES-0001", repo)["nodes"]["PRE-9999"]["missing"]
    with pytest.raises(ValueError):
        report("RES-9999", repo)


def test_sparse_snapshot(repo):
    add_result(repo)
    for name in ("results", "verifications"):
        (repo / name).rename(repo / ("unused-" + name))
    assert "PRE-0001" in report("H-0001", repo)["downstream"]


@pytest.mark.parametrize("target, flag", [
    ("OBJ-0001", "out_of_scope"),
    ("RES-9999", "missing"),
])
def test_verification_target_scope(repo, target, flag):
    row = verification("VER-0001", "reviewer", "human-affiliated", target=target)
    write(repo, "verifications/VER-0001.yaml", row)
    assert report("VER-0001", repo)["nodes"][target] == {flag: True}


@pytest.mark.parametrize("args", [("--root",""), ("--root",".","--root","other")])
def test_cli_rejects_ambiguous_paths(args):
    import subprocess
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parents[1] / "tools/research_graph.py"
    proc = subprocess.run([sys.executable, str(script), "RES-0001", *args],
                          capture_output=True, text=True)
    assert proc.returncode == 2
    assert not proc.stdout

def test_dangling_record_directory_is_not_empty(repo):
    add_result(repo)
    directory = repo / "verifications"
    directory.rename(repo / "retained-verifications")
    directory.symlink_to(repo / "nonexistent", target_is_directory=True)
    with pytest.raises(FileNotFoundError):
        report("RES-0001", repo)


def test_verification_directory_spelling(repo):
    add_result(repo)
    row = dict(verification("VER-0001", "reviewer", "human-affiliated"), outcome="disputes")
    write(repo, "verifications/VER-0001.yaml", row)
    assert report("RES-0001", repo)["downstream"] == ["VER-0001"]
    staging = repo / "staging"
    (repo / "verifications").rename(staging)
    staging.rename(repo / "Verifications")
    with pytest.raises(ValueError, match="Unexpected Verifications"):
        report("RES-0001", repo)


def test_ambiguous_root_names(repo, monkeypatch):
    from pathlib import Path

    iterdir = Path.iterdir

    def ambiguous(path):
        yield from iterdir(path)
        if path == repo:
            yield repo / "Verifications"

    monkeypatch.setattr(Path, "iterdir", ambiguous)
    with pytest.raises(ValueError, match="Unexpected Verifications"):
        report("H-0001", repo)


@pytest.mark.parametrize("folder", ["", "verifications"])
def test_graph_surfaces_listing_errors(repo, monkeypatch, folder):
    from pathlib import Path

    iterdir = Path.iterdir

    def deny(path):
        if path == repo / folder:
            raise PermissionError("listing denied")
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", deny)
    with pytest.raises(PermissionError, match="listing denied"):
        report("H-0001", repo)

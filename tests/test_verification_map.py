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


@pytest.mark.parametrize("args", [("--root",""), ("--root",".","--root","other")])
def test_cli_rejects_ambiguous_paths(args):
    import subprocess
    import sys
    from pathlib import Path

    script = Path(__file__).resolve().parents[1] / "tools/verification_map.py"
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

    assert report("RES-0001", repo)
    monkeypatch.setattr(Path, "iterdir", deny)
    with pytest.raises(PermissionError, match="cannot list verifications"):
        report("RES-0001", repo)


@pytest.mark.parametrize("items", [
    {"enum": []}, {"$ref": "#/$defs/aspects"}, {"enum": "provenance"},
    {"enum": [" "]}, {"enum": ["provenance", "provenance"]},
])
def test_cli_rejects_unusable_aspect_enum(repo, monkeypatch, capsys, items):
    import sys
    from types import SimpleNamespace

    import verification_map

    add_result(repo)
    schema = {"properties": {"checked": {"items": items}},
              "$defs": {"aspects": {"enum": ["provenance"]}}}
    monkeypatch.setattr(verification_map, "load_schemas",
                        lambda _: {"verification": SimpleNamespace(schema=schema)})
    monkeypatch.setattr(sys, "argv", ["verification_map", "RES-0001", "--root", str(repo)])
    with pytest.raises(SystemExit) as exc:
        verification_map.main()
    assert exc.value.code == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert "checked aspect" in captured.err

"""Only synthetic manifests and local temporary files."""
import hashlib
import json
import os
import subprocess
import sys

import pytest

from test_validate import REPO, add_result, edit, repo  # noqa: F401

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")
RESULT = "results/RES-0001.yaml"
DATA = b"\x00\xff\r\n" * 300_000
SHA = hashlib.sha256(DATA).hexdigest()
PREFIX = "https://example.org/proof/blob/" + "a" * 40 + "/"


def run(repo, items, code=1, *, url_prefix=None, repeat_prefix=None, conflicts=None):
    add_result(repo)
    edit(repo, RESULT, lambda r: r["reproduction"].update(
        command="touch EXECUTED", artifacts=[{"path": p, "sha256": h} for p, h in items]
    ))
    options = [] if url_prefix is None else ["--url-prefix", url_prefix]
    if repeat_prefix is not None:
        options.append(f"--url-prefix={repeat_prefix}")
    before = (repo / RESULT).read_bytes()
    result = subprocess.run(
        [sys.executable, str(REPO / "tools/verify_artifacts.py"), RESULT,
         "--artifact-root", "bundle", *options], cwd=repo, capture_output=True, text=True, timeout=10,
    )
    assert (repo / RESULT).read_bytes() == before
    assert not (repo / "EXECUTED").exists()
    assert result.returncode == code, result.stderr
    if code == 2:
        assert "Traceback" not in result.stderr
        assert not result.stdout
        if repeat_prefix is not None:
            assert "conflicting --url-prefix" in result.stderr
        elif url_prefix is not None:
            assert "expected an HTTPS directory" in result.stderr
        return
    report = json.loads(result.stdout)
    assert report["id"] == "RES-0001"
    assert report["all_match"] is (code == 0)
    if conflicts is None:
        assert "mapping_conflicts" not in report
    else:
        assert report["mapping_conflicts"] == conflicts
    return report["artifacts"]


def test_reads_raw_bytes_under_explicit_root(repo):
    (repo / "bundle/sub").mkdir(parents=True)
    (repo / "bundle/sub/data").write_bytes(DATA)
    rows = run(repo, [("sub/data", SHA)], 0)
    assert rows == [dict(path="sub/data", expected=SHA, actual=SHA, status="matches")]


@pytest.mark.parametrize("prefix", ["", PREFIX])
def test_manifest_requires_exact_directory_and_file_names(repo, prefix):
    folder = repo / "bundle/Proofs"
    folder.mkdir(parents=True)
    (folder / "Summary.csv").write_bytes(DATA)
    names = ["Proofs/Summary.csv", "proofs/Summary.csv", "Proofs/summary.csv", "Proofs/Summary.csv"]
    rows = run(repo, [(prefix + name, SHA) for name in names], url_prefix=prefix or None)
    assert [r["status"] for r in rows] == ["matches", "missing", "missing", "matches"]
    assert all("actual" not in r for r in rows[1:3])
    if prefix:
        assert [r["local_path"] for r in rows] == names


def test_available_bytes_do_not_override_the_listed_spelling(tmp_path, monkeypatch):
    from verify_artifacts import check

    # Simulate an alias even on a case-sensitive checkout. The leaf can be
    # opened under either spelling, but the directory lists just one.
    (tmp_path / "data").write_bytes(DATA)
    (tmp_path / "DATA").write_bytes(DATA)
    root = os.open(tmp_path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        monkeypatch.setattr(os, "listdir", lambda fd: ["data"])
        assert check(root, {"path": "DATA", "sha256": SHA})["status"] == "missing"
        assert check(root, {"path": "data", "sha256": SHA})["status"] == "matches"
    finally:
        os.close(root)


@pytest.mark.parametrize("alias", ["res-0001.yaml", "RES-0001.YAML"])
def test_result_filename_must_match_the_directory_entry(tmp_path, alias, monkeypatch, capsys):
    import verify_artifacts

    add_result(tmp_path)
    edit(tmp_path, RESULT, lambda r: r["reproduction"]["artifacts"][0].update(sha256=SHA))
    root = tmp_path / "bundle"
    root.mkdir()
    (root / "out.csv").write_bytes(DATA)
    path = tmp_path / RESULT
    actual = path.rename(path.with_name(alias))

    # Simulate a case-insensitive open on Linux too. The command-line
    # spelling matches the ID, but the file on disk has a different name.
    load = verify_artifacts.load_yaml
    monkeypatch.setattr(verify_artifacts, "load_yaml", lambda requested: load(actual))
    with pytest.raises(SystemExit) as exc:
        verify_artifacts.main([str(path), "--artifact-root", str(root)])
    output = capsys.readouterr()
    assert exc.value.code == 2 and not output.out
    assert "result filename" in output.err and "Traceback" not in output.err


def test_all_entries_including_conflicting_repeats(repo):
    (repo / "bundle").mkdir()
    (repo / "bundle/x").write_bytes(DATA)
    rows = run(repo, [("x", "0" * 64), ("absent", SHA), ("x", SHA)])
    assert [r["status"] for r in rows] == ["mismatch", "missing", "matches"]
    assert rows[0]["actual"] == SHA


def test_mapping_conflicts_identify_missing_files_and_all_declarations(repo):
    (repo / "bundle").mkdir()
    items = [
        ("sub/data", SHA), (PREFIX + "other", "0" * 64),
        (PREFIX + "sub/data", SHA), ("other", SHA), ("sub/data", "1" * 64),
    ]
    rows = run(repo, items, url_prefix=PREFIX, conflicts=[
        {"local_path": "sub/data", "artifact_indices": [0, 2, 4]},
        {"local_path": "other", "artifact_indices": [1, 3]},
    ])
    assert [row["status"] for row in rows] == ["missing"] * len(items)
    assert [row["path"] for row in rows] == [path for path, _ in items]
    run(repo, items)  # No mapping, so the two spellings remain separate.


def test_mapping_conflicts_require_two_spellings_of_a_valid_local_path(repo):
    (repo / "bundle").mkdir()
    items = [
        ("one", SHA), ("one", "0" * 64),
        (PREFIX + "two", SHA), (PREFIX + "two", "0" * 64),
        ("../three", SHA), (PREFIX + "../three", "0" * 64),
        ("four", SHA), (PREFIX + "%66our", "0" * 64),
        ("five", SHA), (PREFIX + "five?download", "0" * 64),
    ]
    run(repo, items, url_prefix=PREFIX)


def test_mapped_and_relative_paths_share_one_digest_per_run(tmp_path, monkeypatch, capsys):
    import verify_artifacts

    other = b"second version"
    other_sha = hashlib.sha256(other).hexdigest()
    add_result(tmp_path)
    edit(tmp_path, RESULT, lambda r: r["reproduction"].update(artifacts=[
        {"path": PREFIX + "sub/data", "sha256": SHA},
        {"path": "sub/data", "sha256": other_sha},
        {"path": "data", "sha256": other_sha},
    ]))
    root = tmp_path / "bundle"
    (root / "sub").mkdir(parents=True)
    (root / "data").write_bytes(other)
    args = [str(tmp_path / RESULT), "--artifact-root", str(root), "--url-prefix", PREFIX]
    measured = []
    measure = verify_artifacts.local_sha256

    def observe(fd, name, **kwargs):
        measured.append(name)
        return measure(fd, name, **kwargs)

    monkeypatch.setattr(verify_artifacts, "local_sha256", observe)
    for content, expected in [(DATA, ["matches", "mismatch", "matches"]),
                              (other, ["mismatch", "matches", "matches"])]:
        measured.clear()
        (root / "sub/data").write_bytes(content)
        assert verify_artifacts.main(args) == 1
        report = json.loads(capsys.readouterr().out)
        assert report["mapping_conflicts"] == [
            {"local_path": "sub/data", "artifact_indices": [0, 1]},
        ]
        rows = report["artifacts"]
        assert [r["status"] for r in rows] == expected
        assert rows[0]["actual"] == rows[1]["actual"]
        assert measured == ["sub/data", "data"]


@pytest.mark.parametrize("prefix", ["", PREFIX])
def test_nested_walk_releases_directories_and_preserves_the_root(tmp_path, monkeypatch, prefix):
    from verify_artifacts import check

    folder = tmp_path / "a/b/c/d"
    folder.mkdir(parents=True)
    (folder / "data").write_bytes(DATA)
    (folder / "link").symlink_to(tmp_path, target_is_directory=True)
    (tmp_path / "sibling").write_bytes(DATA)

    # Track real opens without changing the test runner's descriptor limit.
    real_open, real_close = os.open, os.close
    live = set()

    def track_open(*args, **kwargs):
        assert len(live) < 2  # the current directory and its next entry
        fd = real_open(*args, **kwargs)
        live.add(fd)
        return fd

    def track_close(fd):
        live.remove(fd)
        real_close(fd)

    root = real_open(tmp_path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with monkeypatch.context() as patch:
            patch.setattr(os, "open", track_open)
            patch.setattr(os, "close", track_close)
            listings = {}
            for name, status in [("a/b/c/d/data", "matches"), ("a/b/c/d/absent", "missing"),
                                 ("a/b/c/d/link/sibling", "unreadable"), ("sibling", "matches")]:
                item = {"path": prefix + name, "sha256": SHA}
                row = check(root, item, prefix or None, listings=listings)
                assert row["status"] == status
                assert not live
    finally:
        real_close(root)


def test_stays_inside_bundle_and_refuses_special_files(repo):
    root = repo / "bundle"
    root.mkdir()
    (repo / "outside").write_bytes(DATA)
    (root / "link").symlink_to(repo / "outside")
    (root / "up").symlink_to(repo, target_is_directory=True)
    os.mkfifo(root / "pipe")
    (root / "dir").mkdir()
    names = ["link", "up/outside", "pipe", "dir", "../outside",
             str(repo / "outside"), "C:/outside", r"..\outside", "dir/../x"]
    rows = run(repo, [(name, SHA) for name in names])
    assert len(rows) == len(names)
    assert all(r["status"] == "unreadable" and "actual" not in r for r in rows)


@pytest.mark.parametrize("suffix", ["/", "/."])
def test_result_directory_suffix_cannot_produce_a_match(repo, suffix):
    (repo / "bundle").mkdir()
    (repo / "bundle/x").write_bytes(DATA)
    run(repo, [("x", SHA)], 0)
    result = subprocess.run(
        [sys.executable, str(REPO / "tools/verify_artifacts.py"), RESULT + suffix,
         "--artifact-root", "bundle/"], cwd=repo, capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 2 and not result.stdout
    assert "result" in result.stderr and "Traceback" not in result.stderr


def test_empty_manifest_supplies_no_evidence(repo):
    (repo / "bundle").mkdir()
    assert run(repo, []) == []


def test_invalid_record_or_missing_root_is_input_error(repo):
    run(repo, [("x", SHA)], 2)
    (repo / "bundle").mkdir()
    run(repo, [("x", "bad")], 2)


@pytest.mark.parametrize("args, reason", [
    (["--artifact-root", ""], "nonempty"),
    (["--artifact-root", "nonexistent", "--artifact-root", "bundle"], "conflicting"),
])
def test_url_mapping_rejects_ambiguous_artifact_roots(repo, args, reason):
    # Both implicit cwd and last-option-wins would give a false match.
    (repo / "data").write_bytes(DATA)
    (repo / "bundle").mkdir()
    (repo / "bundle/data").write_bytes(DATA)
    run(repo, [(PREFIX + "data", SHA)], 0, url_prefix=PREFIX)

    result = subprocess.run(
        [sys.executable, str(REPO / "tools/verify_artifacts.py"), RESULT,
         "--url-prefix", PREFIX, *args], cwd=repo, capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 2 and not result.stdout
    assert "--artifact-root" in result.stderr and reason in result.stderr


def test_url_mapping_is_explicit_and_keeps_the_manifest_path(repo):
    (repo / "bundle/sub").mkdir(parents=True)
    (repo / "bundle/sub/data").write_bytes(DATA)
    url = PREFIX + "sub/data"
    assert run(repo, [(url, SHA)])[0]["status"] == "unreadable"
    rows = run(repo, [(url, SHA), ("sub/data", SHA)], 0, url_prefix=PREFIX)
    assert rows == [
        dict(path=url, local_path="sub/data", expected=SHA, actual=SHA, status="matches"),
        dict(path="sub/data", expected=SHA, actual=SHA, status="matches"),
    ]


def test_url_mapping_never_guesses_a_basename_or_decodes_a_suffix(repo):
    (repo / "bundle").mkdir()
    (repo / "bundle/data").write_bytes(DATA)
    items = [(PREFIX + "data", "0" * 64), (PREFIX + "sub/data", SHA),
             (PREFIX + "%64ata", SHA), (PREFIX.replace("a" * 40, "b" * 40) + "data", SHA)]
    rows = run(repo, items, url_prefix=PREFIX)
    assert [r["status"] for r in rows] == ["mismatch", "missing", "missing", "unreadable"]


def test_url_mapping_preserves_local_path_checks(repo):
    root = repo / "bundle"
    root.mkdir()
    (repo / "outside").write_bytes(DATA)
    (root / "link").symlink_to(repo / "outside")
    names = ["", "/outside", "../outside", "link", "a/../outside", "C:/outside",
             r"..\outside", "data?raw=true", "data#part"]
    rows = run(repo, [(PREFIX + n, SHA) for n in names], url_prefix=PREFIX)
    assert len(rows) == len(names)
    assert all(r["status"] == "unreadable" and "actual" not in r for r in rows)


@pytest.mark.parametrize("prefix", ["https://", "http://example.org/", "https://example.org/abc",
                                    "https://example.org/?key=/", "https://example.org/#part/"])
def test_invalid_url_prefix_is_an_input_error(repo, prefix):
    (repo / "bundle").mkdir()
    run(repo, [("data", SHA)], 2, url_prefix=prefix)


def test_later_url_prefix_cannot_replace_a_different_revision(repo):
    (repo / "bundle").mkdir()
    (repo / "bundle/data").write_bytes(DATA)
    items = [(PREFIX + "data", SHA)]
    other = PREFIX.replace("a" * 40, "b" * 40)
    run(repo, items, 0, url_prefix=PREFIX, repeat_prefix=PREFIX)
    for first, last in [(other, PREFIX), (PREFIX, other)]:
        run(repo, items, 2, url_prefix=first, repeat_prefix=last)

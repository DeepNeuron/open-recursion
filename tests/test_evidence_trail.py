import json
import subprocess
import sys

from test_validate import (
    REPO, add_cast, add_result, codes, edit, load_yaml, pinned_reproduction,
    record_digest, repo, verification, write,
)


def run(root, *args, result="RES-0001"):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/evidence_trail.py"), result, "--root", str(root), *args],
        capture_output=True, text=True, check=False,
    )


def test_trace_shows_links_pins_and_disagreement(repo):
    add_result(repo)
    digest = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    for number, pin, outcome in [(1, digest, "confirms"), (2, "0" * 64, "disputes"), (3, None, "partial")]:
        vid = f"VER-{number:04}"
        entry = verification(vid, "reviewer", "human-affiliated", method="reproduction")
        entry["outcome"] = outcome
        if pin is not None:
            entry["target_sha256"] = pin
        write(repo, f"verifications/{vid}.yaml", entry)
    write(repo, "verifications/VER-0004.yaml",
          verification("VER-0004", "reviewer", "human-affiliated", target="H-0001"))

    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["preregistration"]["id"] == "PRE-0001"
    assert report["hypothesis"]["available"]
    assert report["mixed_recorded_outcomes"]
    assert report["gaps"] == []
    assert [row["pin_status"] for row in report["verifications"]] == ["matches", "stale", "unpinned"]
    assert report["verifications"][0]["declared_independence"] == "human-affiliated"
    rendered = run(repo).stdout
    assert "[H-0001](hypotheses/H-0001.yaml)" in rendered
    assert "both confirms and disputes" in rendered


def test_historical_and_current_pins_follow_the_validator(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    path = "results/RES-0001.yaml"
    original = (repo / "verifications/VER-0001.yaml").read_bytes()

    def statuses():
        proc = run(repo, "--format", "json")
        assert proc.returncode == 0, proc.stderr
        report = json.loads(proc.stdout)
        assert report["result"]["digest"] == record_digest(load_yaml(repo / path))
        return [v["pin_status"] for v in report["verifications"]]

    assert statuses() == ["matches"]
    edit(repo, path, lambda r: r.update(status="retracted", retraction_reason="Wrong units."))
    current = verification("VER-0002", "outsider", "human-external", method="reproduction")
    current["target_sha256"] = record_digest(load_yaml(repo / path))
    write(repo, "verifications/VER-0002.yaml", current)
    assert statuses() == ["historical", "matches"]
    assert not codes(repo)
    rendered = run(repo).stdout
    assert "pin: historical" in rendered and "pin: matches" in rendered
    assert "no credit for the current record" in rendered

    edit(repo, path, lambda r: r.update(retraction_reason="Wrong input file."))
    assert statuses() == ["historical", "stale"]
    assert codes(repo) == {"STALE"}

    edit(repo, path, lambda r: r.update(summary="A different claim."))
    assert statuses() == ["stale", "stale"]
    assert "pin: historical" not in run(repo).stdout
    assert codes(repo) == {"STALE"}
    assert (repo / "verifications/VER-0001.yaml").read_bytes() == original


def test_active_record_with_a_reason_gets_no_historical_exception(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    edit(repo, "results/RES-0001.yaml", lambda r: r.update(retraction_reason="Wrong units."))
    assert "pin: stale" in run(repo).stdout
    assert {"STALE", "CONF"} <= codes(repo)


def test_missing_prereg_and_invalid_verification_are_visible(repo):
    add_result(repo)
    (repo / "prereg/PRE-0001.yaml").unlink()
    (repo / "verifications/VER-0001.yaml").write_text("target: [", encoding="utf-8")
    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["hypothesis"] is None
    assert report["verifications"] == []
    assert report["gaps"] == ["Missing prereg/PRE-0001.yaml", "Unreadable YAML: verifications/VER-0001.yaml"]


def test_missing_result_and_bad_id_have_distinct_exit_codes(repo):
    missing = run(repo, "--format", "json", result="RES-9999")
    assert missing.returncode == 1
    assert not json.loads(missing.stdout)["result"]["available"]
    invalid = run(repo, result="../RES-0001")
    assert invalid.returncode == 2
    assert "invalid result ID" in invalid.stderr


def test_check_scope_distinguishes_otherwise_identical_verifications(repo):
    add_result(repo)
    entry = verification("VER-0001", "reviewer", "human-affiliated", method="review")
    entry["outcome"] = "confirms"

    for checked in (["provenance"], ["semantic-correctness", "completeness"]):
        entry["checked"] = checked
        write(repo, "verifications/VER-0001.yaml", entry)
        structured = run(repo, "--format", "json")
        rendered = run(repo)
        assert structured.returncode == 0, structured.stderr
        assert rendered.returncode == 0, rendered.stderr
        assert json.loads(structured.stdout)["verifications"][0]["checked"] == checked
        assert f"review, confirms; checked: {', '.join(checked)};" in rendered.stdout


def test_missing_verification_directory_is_distinct_from_an_empty_one(tmp_path):
    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))

    missing = run(tmp_path, "--format", "json")
    assert missing.returncode == 0, missing.stderr
    report = json.loads(missing.stdout)
    assert report["hypothesis"]["available"]
    assert report["verifications"] == []
    assert report["gaps"] == ["Missing verifications/"]
    assert "## Gaps\n\n- Missing verifications/" in run(tmp_path).stdout

    (tmp_path / "verifications").mkdir()
    empty = run(tmp_path, "--format", "json")
    assert empty.returncode == 0, empty.stderr
    assert json.loads(empty.stdout) == {**report, "gaps": []}


def test_disappearing_verification_directory_stops_report(repo, monkeypatch, capsys):
    from pathlib import Path

    import evidence_trail
    import pytest

    add_result(repo)
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, "verifications/VER-0001.yaml", dict(review, outcome="disputes"))
    iterdir = Path.iterdir

    def move_before_listing(path):
        if path == repo / "verifications":
            path.rename(repo / "moved")
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", move_before_listing)
    with pytest.raises(SystemExit) as stopped:
        evidence_trail.main(["RES-0001", "--root", str(repo), "--format", "json"])
    captured = capsys.readouterr()
    assert stopped.value.code == 2 and not captured.out
    assert "verifications" in captured.err


def _check_listing_change(tmp_path, monkeypatch, capsys, change):
    from pathlib import Path

    import evidence_trail
    import pytest

    iterdir = Path.iterdir

    def change_after_listing(path):
        entries = list(iterdir(path))
        if path == tmp_path / "verifications":
            change(path)
        return iter(entries)

    add_result(tmp_path)
    monkeypatch.setattr(Path, "iterdir", change_after_listing)
    with pytest.raises(SystemExit) as stopped:
        evidence_trail.main(["RES-0001", "--root", str(tmp_path), "--format", "json"])
    captured = capsys.readouterr()
    assert stopped.value.code == 2 and not captured.out
    assert "verifications" in captured.err and "changed" in captured.err


def test_swapped_verification_directory_stops_report(tmp_path, monkeypatch, capsys):
    import os

    directory = tmp_path / "verifications"
    replacement = tmp_path / "replacement"
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(directory, "VER-0001.yaml", dict(review, outcome="disputes"))
    write(replacement, "VER-0001.yaml", dict(review, outcome="confirms"))
    # Identical names and timestamps need not mean the same directory.
    stamp = directory.stat().st_mtime_ns
    os.utime(replacement, ns=(stamp, stamp))

    def swap(path):
        path.rename(tmp_path / "original")
        replacement.rename(path)

    _check_listing_change(tmp_path, monkeypatch, capsys, swap)


def test_new_dispute_after_listing_stops_report(tmp_path, monkeypatch, capsys):
    import os

    (tmp_path / "verifications").mkdir()

    def add(path):
        review = verification("VER-0001", "reviewer", "human-affiliated")
        write(path, "VER-0001.yaml", dict(review, outcome="disputes"))
        # Make the change observable even on a coarse filesystem.
        os.utime(path, (1_600_000_000, 1_600_000_000))

    _check_listing_change(tmp_path, monkeypatch, capsys, add)


def test_failed_verification_scan_does_not_emit_an_empty_report(tmp_path):
    add_result(tmp_path)
    (tmp_path / "verifications").write_text("not a directory", encoding="utf-8")
    for args in [(), ("--format", "json")]:
        proc = run(tmp_path, *args)
        assert proc.returncode == 2
        assert "verifications" in proc.stderr
        assert "Traceback" not in proc.stderr
        assert proc.stdout == ""


def test_misnamed_reviews_are_gaps_and_never_count_as_evidence(tmp_path):
    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    directory = tmp_path / "verifications"
    write(directory, "VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    other = verification("VER-0002", "outsider", "human-external")
    other["outcome"] = "disputes"
    write(directory, "VER-0002.yml", other)
    # A bad suffix with a valid sibling's stem must not cause a second read.
    write(directory, "VER-0001.bak", other)
    write(directory, "[copy](review).yaml", other)
    (directory / "README.md").write_text("Notes", encoding="utf-8")

    proc = run(tmp_path, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert not report["mixed_recorded_outcomes"]
    assert sorted(report["gaps"]) == [
        "Invalid verification filename: verifications/%5Bcopy%5D%28review%29.yaml",
        "Invalid verification filename: verifications/VER-0001.bak",
        "Invalid verification filename: verifications/VER-0002.yml",
    ]
    assert "verifications/VER-0002.yml" in run(tmp_path).stdout

    write(directory, "VER-0002.yaml", other)
    assert json.loads(run(tmp_path, "--format", "json").stdout)["mixed_recorded_outcomes"]


def test_readme_directory_is_a_gap_not_a_source_of_reviews(tmp_path):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    directory = tmp_path / "verifications"
    write(directory, "VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    dispute = verification("VER-0002", "outsider", "human-external")
    dispute["outcome"] = "disputes"
    write(directory, "README.md/VER-0002.yaml", dispute)

    report = evidence_trail.trace(tmp_path, "RES-0001")
    assert report["gaps"] == ["Expected a regular file: verifications/README.md"]
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert not report["mixed_recorded_outcomes"]


def test_broken_verification_directory_link_is_a_scan_error(tmp_path):
    if sys.platform == "win32":
        import pytest
        pytest.skip("symlink creation may require privileges")

    add_result(tmp_path)
    (tmp_path / "verifications").symlink_to("absent", target_is_directory=True)
    proc = run(tmp_path, "--format", "json")
    assert proc.returncode == 2
    assert "verifications" in proc.stderr
    assert proc.stdout == ""


def test_reference_names_must_match_even_on_case_insensitive_filesystems(tmp_path, monkeypatch):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    (tmp_path / "verifications").mkdir()

    # Simulate a case-insensitive open even on Linux CI.
    def load_case_insensitive(path):
        for entry in path.parent.iterdir():
            if entry.name.lower() == path.name.lower():
                return load_yaml(entry)
        raise FileNotFoundError(path)

    monkeypatch.setattr(evidence_trail, "load_yaml", load_case_insensitive)
    for key, rel in (("result", "results/RES-0001.yaml"),
                     ("preregistration", "prereg/PRE-0001.yaml"),
                     ("hypothesis", hypothesis)):
        path = tmp_path / rel
        alias = path.rename(path.with_name(path.name.lower()))
        report = evidence_trail.trace(tmp_path, "RES-0001")
        assert not report[key]["available"]
        assert report["gaps"] == [
            f"Skipped {alias.relative_to(tmp_path).as_posix()} (expected {path.name})",
            f"Missing {rel}",
        ]
        alias.rename(path)
        assert evidence_trail.trace(tmp_path, "RES-0001")["gaps"] == []


def test_directory_case_matters_even_if_the_filesystem_accepts_it(tmp_path):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    write(tmp_path, "verifications/VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    baseline = evidence_trail.trace(tmp_path, "RES-0001")
    assert not baseline["gaps"] and len(baseline["verifications"]) == 1

    for name, field in (("results", "result"), ("prereg", "preregistration"),
                        ("hypotheses", "hypothesis"), ("verifications", "verifications")):
        directory = tmp_path / name
        alias = directory.rename(tmp_path / name.title())
        report = evidence_trail.trace(tmp_path, "RES-0001")
        assert f"Skipped {alias.name} (expected {name}/)" in report["gaps"]
        if name == "verifications":
            assert "Missing verifications/" in report["gaps"]
            assert not report[field]
        else:
            assert not report[field]["available"]
        alias.rename(directory)
        assert evidence_trail.trace(tmp_path, "RES-0001") == baseline


def test_second_verification_directory_does_not_hide_a_gap(tmp_path, monkeypatch):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    write(tmp_path, "verifications/VER-0001.yaml", verification("VER-0001", "reviewer", "human-affiliated"))
    # A case-sensitive tree can contain both names. Simulate its listing on any host.
    original = type(tmp_path).iterdir

    def listing(path):
        yield from original(path)
        if path == tmp_path:
            yield path / "Verifications"

    monkeypatch.setattr(type(tmp_path), "iterdir", listing)
    report = evidence_trail.trace(tmp_path, "RES-0001")
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert report["gaps"] == ["Skipped Verifications (expected verifications/)"]
    assert report["gaps"][0] in evidence_trail.markdown(report)


def test_trail_names_case_conflicts_only_for_referenced_files(tmp_path, monkeypatch):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    (tmp_path / "verifications").mkdir()
    baseline = evidence_trail.trace(tmp_path, "RES-0001")

    # Include aliases before and after the real files, even on a disk that
    # only stores one spelling. No skipped path needs to be readable.
    original = type(tmp_path).iterdir

    def listing(path):
        if path == tmp_path / "results":
            yield path / "res-0001.yaml"
            yield path / "RES-0002.YAML"
        yield from original(path)
        if path == tmp_path / "results":
            yield path / "RES-0001.YAML"
        if path == tmp_path / "prereg":
            yield path / "pre-0001.yaml"
        if path == tmp_path / "hypotheses":
            yield path / "H-0001.YAML"

    monkeypatch.setattr(type(tmp_path), "iterdir", listing)
    report = evidence_trail.trace(tmp_path, "RES-0001")
    gaps = [
        "Skipped results/RES-0001.YAML (expected RES-0001.yaml)",
        "Skipped results/res-0001.yaml (expected RES-0001.yaml)",
        "Skipped prereg/pre-0001.yaml (expected PRE-0001.yaml)",
        "Skipped hypotheses/H-0001.YAML (expected H-0001.yaml)",
    ]
    assert report == {**baseline, "gaps": gaps}
    rendered = evidence_trail.markdown(report)
    assert all(gap in rendered for gap in gaps)


def test_linked_yml_copies_are_gaps_and_never_replace_yaml_records(tmp_path):
    import evidence_trail

    add_result(tmp_path)
    hypothesis = "hypotheses/H-0001.yaml"
    write(tmp_path, hypothesis, load_yaml(REPO / hypothesis))
    result = load_yaml(tmp_path / "results/RES-0001.yaml")
    review = verification("VER-0001", "reviewer", "human-affiliated")
    write(tmp_path, "verifications/VER-0001.yaml", dict(review, target_sha256=record_digest(result)))
    baseline = evidence_trail.trace(tmp_path, "RES-0001")
    assert not baseline["gaps"] and baseline["verifications"][0]["pin_status"] == "matches"

    write(tmp_path, "results/RES-0001.yml",
          dict(result, status="retracted", retraction_reason="Wrong units"))
    # The scan should only inspect names, even if the extra paths cannot be read as files.
    for rel in ("prereg/pre-0001.YML", "hypotheses/H-0001.yml",
                "results/RES-0002.yml", "results/RES-0001.yml.bak"):
        (tmp_path / rel).mkdir()

    report = evidence_trail.trace(tmp_path, "RES-0001")
    gaps = [
        "Skipped results/RES-0001.yml (expected RES-0001.yaml)",
        "Skipped prereg/pre-0001.YML (expected PRE-0001.yaml)",
        "Skipped hypotheses/H-0001.yml (expected H-0001.yaml)",
    ]
    assert report == {**baseline, "gaps": gaps}
    assert all(gap in evidence_trail.markdown(report) for gap in gaps)

    (tmp_path / "results/RES-0001.yaml").unlink()
    missing = evidence_trail.trace(tmp_path, "RES-0001")
    assert not missing["result"]["available"]
    assert missing["gaps"] == [
        "Skipped results/RES-0001.yml (expected RES-0001.yaml)",
        "Missing results/RES-0001.yaml",
    ]
    assert all(gap in evidence_trail.markdown(missing) for gap in missing["gaps"])


def test_padded_target_is_a_gap_not_a_direct_verification(repo):
    import evidence_trail

    add_cast(repo)
    add_result(repo)
    pinned_reproduction(repo)
    review = verification("VER-0002", "reviewer", "human-affiliated")
    review["outcome"] = "disputes"
    review["target_sha256"] = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    path = repo / "verifications/VER-0002.yaml"
    write(repo, "verifications/VER-0002.yaml", review)
    # A YAML literal block keeps its last line break unless explicitly stripped.
    block = path.read_text(encoding="utf-8").replace("target: RES-0001", "target: |\n  RES-0001")
    path.write_text(block, encoding="utf-8")
    assert load_yaml(path)["target"] == "RES-0001\n"

    report = evidence_trail.trace(repo, "RES-0001")
    gap = "Skipped verifications/VER-0002.yaml (whitespace around target RES-0001)"
    assert report["gaps"] == [gap]
    assert gap in evidence_trail.markdown(report)
    assert [v["id"] for v in report["verifications"]] == ["VER-0001"]
    assert not report["mixed_recorded_outcomes"]

    path.write_text(block.replace("target: |", "target: |-"), encoding="utf-8")
    exact = evidence_trail.trace(repo, "RES-0001")
    assert exact["gaps"] == []
    assert exact["mixed_recorded_outcomes"]
    assert [v["pin_status"] for v in exact["verifications"]] == ["matches", "matches"]


def test_target_whitespace_gap_is_specific_to_the_requested_id(repo):
    import evidence_trail

    add_result(repo)
    for index, target in enumerate(["\u00a0RES-0001\t", "RES-0002\n", "res-0001", "PRE-0001"], 1):
        vid = f"VER-{index:04d}"
        write(repo, f"verifications/{vid}.yaml",
              verification(vid, "reviewer", "human-affiliated", target=target))
    report = evidence_trail.trace(repo, "RES-0001")
    assert report["verifications"] == []
    assert report["gaps"] == [
        "Skipped verifications/VER-0001.yaml (whitespace around target RES-0001)",
    ]

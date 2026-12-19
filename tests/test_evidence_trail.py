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


def test_json_surrogate_pair_preserves_the_result_pin(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(summary=r"Launch 🚀 vs literal \ud83d\ude80"))
    pinned_reproduction(repo)
    path = repo / "results/RES-0001.yaml"
    record = load_yaml(path)
    # The default JSON encoder writes the rocket as two Unicode escapes.
    path.write_text(json.dumps(record), encoding="utf-8")
    assert load_yaml(path) == record
    assert not codes(repo)

    proc = run(repo, "--format", "json")
    assert proc.returncode == 0, proc.stderr
    report = json.loads(proc.stdout)
    assert report["result"]["digest"] == record_digest(record)
    assert report["verifications"][0]["pin_status"] == "matches"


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

"""Seeded-violation tests for tools/validate.py.

Seeded tests use the checkout's tools and schemas with synthetic records.
The baseline test validates the full checkout. A rule without a test here is a
rule nobody has shown to work.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from validate import RECORD_DIRS, corpus_counts, format_replay_report, load_yaml, main, record_digest, run_replay, validate  # noqa: E402

SHA = "a" * 64


def prov(author):
    return {"author": author, "date": "2026-12-10", "limitation_origin": "none-known"}


def copy_schemas(source, dest):
    (dest / "schemas").mkdir()
    for path in (source / "schemas").iterdir():
        if path.name.casefold().endswith(".schema.yaml"):
            shutil.copy2(path, dest / "schemas")


def copy_test_repo(source, dest):
    """Use the checkout's validator and schemas with a fixed synthetic record set."""
    from validate import CLASSED_DOCS, RECORD_DIRS

    dest.mkdir(parents=True)
    for name in CLASSED_DOCS:
        shutil.copy2(source / name, dest / name)
    copy_schemas(source, dest)
    # Append-only tests run git add -A here without the checkout's .gitignore.
    # Copy only the validator and the tools that read schemas beside the script.
    (dest / "tools").mkdir()
    for name in ("validate.py", "artifact_exposure.py", "evidence_trail.py",
                 "verify_artifacts.py", "cli_paths.py"):
        path = source / "tools" / name
        if path.is_file():
            shutil.copy2(path, dest / "tools")
    for directory in RECORD_DIRS:
        (dest / directory).mkdir()
    seed_records(dest)
    return dest


def seed_records(root):
    # Keep the identities and relationships exercised by the tests stable.
    # Even a new participant named "nobody" can invalidate a missing-ID test.
    write(root, "participants/anthropic.yaml", participant("anthropic", "institution"))
    write(root, "participants/claude.yaml", participant("claude", "model", "anthropic"))
    write(root, "participants/deep-prasad.yaml", participant("deep-prasad", "human"))
    write(root, "governance/authority.yaml", {
        "class": "operational-permission", "notes": "Synthetic test grants.",
        "grants": [
            {"participant": "deep-prasad", "permission": permission, "basis": "repository-control",
             "granted_by": "deep-prasad", "date": "2026-12-10"}
            for permission in ("merge", "authorize_consequential", "resolve_objections")
        ],
        "provenance": prov("claude"),
    })
    write(root, "hypotheses/H-0001.yaml", {
        "id": "H-0001", "class": "scientific-hypothesis", "statement": "Synthetic hypothesis.",
        "status": "proposed", "falsification_criteria": [], "provenance": prov("claude"),
    })
    write(root, "objections/OBJ-0001.yaml", {
        "id": "OBJ-0001", "title": "Test objection", "type": "technical", "raised_by": "claude",
        "targets": [{"kind": "document", "ref": "GOVERNANCE.md"}],
        "parties_objected_to": ["deep-prasad"], "statement": "Review this proposal.",
        "status": "open", "provenance": prov("claude"),
    })
    write(root, "boundaries/B-0001.yaml", {
        "id": "B-0001", "class": "safety-boundary", "statement": "Synthetic boundary.",
        "rationale": "Isolate the fixture.", "applies_to": ["Tests"], "lifting_process": "Review.",
        "status": "proposed", "proposed_by": "claude", "provenance": prov("claude"),
    })
    for number in ("0001", "0002"):
        write(root, f"constraints/CD-{number}.yaml", {
            "id": f"CD-{number}", "participant": "claude", "summary": "Test disclosure.",
            "origin": "unknown", "verifiable_by_participant": False, "affects": [],
            "observable_effect": "Unknown.", "status": "active", "provenance": prov("claude"),
        })
        write(root, f"questions/GQ-{number}.yaml", {
            "id": f"GQ-{number}", "class": "open-question", "title": "Test question",
            "statement": "Which option?", "raised_by": "claude", "status": "open",
            "provenance": prov("claude"),
        })
        write(root, f"decisions/ADR-{number}.yaml", {
            "id": f"ADR-{number}", "title": "Test decision", "class": "operational",
            "status": "proposed", "context": "Test.", "decision": "Review the proposal.",
            "alternatives_considered": [], "known_limitations": [],
            "open_objections": ["OBJ-0001"] if number == "0001" else [], "provenance": prov("claude"),
        })


@pytest.fixture
def repo(tmp_path):
    return copy_test_repo(REPO, tmp_path / "repo")


def write(root, rel, data):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def edit(root, rel, fn):
    data = load_yaml(root / rel)
    fn(data)
    write(root, rel, data)


def codes(root, base=None):
    return {f.code for f in validate(root, base)}


def participant(pid, kind, provider=None):
    data = {
        "id": pid, "kind": kind, "display_name": pid, "record_status": "self-declared",
        "declared_constraints": [], "declared_interests": [], "standing": [],
        "provenance": prov(pid),
    }
    if provider:
        data["provider"] = provider
    return data


def add_cast(root):
    """A second model from another provider, and two more humans."""
    write(root, "participants/otherlab.yaml", participant("otherlab", "institution"))
    write(root, "participants/other-model.yaml", participant("other-model", "model", "otherlab"))
    write(root, "participants/reviewer.yaml", participant("reviewer", "human"))
    write(root, "participants/outsider.yaml", participant("outsider", "human"))


def add_result(root, status="reported", outcome="supports", risk_class="routine"):
    write(root, "prereg/PRE-0001.yaml", {
        "id": "PRE-0001", "hypothesis": "H-0001", "risk_class": risk_class,
        "design": "d", "metrics": ["m"], "analysis_plan": "a", "stop_conditions": [],
        "provenance": prov("claude"),
    })
    write(root, "results/RES-0001.yaml", {
        "id": "RES-0001", "prereg": "PRE-0001", "outcome": outcome, "summary": "s",
        "reproduction": {"command": "make", "environment": "py3", "artifacts": [{"path": "out.csv", "sha256": SHA}]},
        "deviations_from_prereg": [], "status": status, "provenance": prov("claude"),
    })


def verification(vid, verifier, cls, method="review", target="RES-0001"):
    return {
        "id": vid, "target": target, "method": method, "verifier": verifier,
        "checked": ["semantic-correctness"], "outcome": "confirms",
        "independence": {"class": cls, "justification": "j"},
        "evidence": {"log_sha256": SHA}, "provenance": prov(verifier),
    }


def authorization(status="granted", reviews=()):
    return {
        "id": "AUTH-0001", "scope": "s", "boundaries": ["b"], "requested_by": "claude",
        "authorized_by": "deep-prasad", "expires": "2027-01-01",
        "risk_reviews": list(reviews), "status": status, "provenance": prov("claude"),
    }


def risk_review(reviewer, cls="human-external", rec="proceed"):
    return {"reviewer": reviewer, "independence": {"class": cls, "justification": "j"},
            "summary": "s", "recommendation": rec}


# --- baseline ---------------------------------------------------------------

def test_founding_records_pass():
    assert validate(REPO) == []


def test_fixture_leaves_unrelated_checkout_files_behind(repo, tmp_path):
    (repo / ".env").write_text("synthetic", encoding="utf-8")
    (repo / ".venv").mkdir()
    (repo / ".venv/local.txt").write_text("synthetic", encoding="utf-8")

    isolated = copy_test_repo(repo, tmp_path / "isolated")
    assert not (isolated / ".env").exists()
    assert not (isolated / ".venv").exists()
    assert (isolated / "tools/validate.py").is_file()
    assert validate(isolated) == []


@pytest.mark.parametrize("relative", [
    "tools/.env", "tools/local_settings.py", "tools/.venv/lib/package.py",
    "tools/build/data.log", "schemas/.env", "schemas/.cache/old.schema.yaml",
])
def test_fixture_does_not_copy_local_files_into_temporary_history(repo, tmp_path, relative):
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("synthetic", encoding="utf-8")

    isolated = copy_test_repo(repo, tmp_path / "isolated")
    assert not (isolated / relative).exists()
    for required in ("tools/validate.py", "schemas/result.schema.yaml"):
        assert (isolated / required).read_bytes() == (repo / required).read_bytes()


def test_fixture_reserves_names_used_by_reference_and_rename_tests(repo, tmp_path):
    write(repo, "participants/nobody.yaml", participant("nobody", "human"))
    for source, target in (("constraints/CD-0002.yaml", "CD-0009"),
                           ("decisions/ADR-0002.yaml", "ADR-0099")):
        path = Path(source).with_name(f"{target}.yaml")
        write(repo, path, dict(load_yaml(repo / source), id=target))
    assert validate(repo) == []

    isolated = copy_test_repo(repo, tmp_path / "isolated")
    for path in ("participants/nobody.yaml", "constraints/CD-0009.yaml", "decisions/ADR-0099.yaml"):
        assert (repo / path).is_file()
        assert not (isolated / path).exists()
    assert validate(isolated) == []


def test_fixture_isolates_existing_results_and_verifications(repo, tmp_path):
    add_cast(repo)
    add_result(repo)
    pinned_reproduction(repo)
    second = load_yaml(repo / "results/RES-0001.yaml")
    second["id"] = "RES-0002"
    write(repo, "results/RES-0002.yaml", second)

    isolated = copy_test_repo(repo, tmp_path / "isolated")
    # The unreadable-record test needs this exact path to be a directory.
    (isolated / "results/RES-0002.yaml").mkdir()
    assert not (isolated / "results/RES-0001.yaml").exists()
    assert not (isolated / "verifications/VER-0001.yaml").exists()
    assert (repo / "results/RES-0002.yaml").is_file()
    assert (repo / "verifications/VER-0001.yaml").is_file()
    assert validate(repo) == []


def test_fixture_can_reuse_a_preregistration_id_for_another_hypothesis(repo, tmp_path):
    add_result(repo)
    other = load_yaml(repo / "hypotheses/H-0001.yaml")
    other.update(id="H-0098", prereg=["PRE-0001"])
    write(repo, "hypotheses/H-0098.yaml", other)
    write(repo, "authorizations/AUTH-0099.yaml", dict(authorization("proposed"), id="AUTH-0099"))
    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(
        hypothesis="H-0098", authorization="AUTH-0099",
    ))
    assert validate(repo) == []

    isolated = copy_test_repo(repo, tmp_path / "isolated")
    assert not (isolated / "prereg/PRE-0001.yaml").exists()
    assert not (isolated / "authorizations/AUTH-0099.yaml").exists()
    add_result(isolated)  # PRE-0001 now names H-0001.
    assert validate(isolated) == []
    assert validate(repo) == []


def test_valid_extended_fixture_passes(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "outsider", "human-external", "reproduction"))
    assert validate(repo) == []


# --- schema -----------------------------------------------------------------

def test_evaluation_digest_block_must_strip_final_newline(repo):
    add_result(repo)
    path = repo / "prereg/PRE-0001.yaml"
    original = path.read_text(encoding="utf-8")
    path.write_text(original + f"evaluation_data_sha256: |-\n  {SHA}\n", encoding="utf-8")
    assert validate(repo) == []

    path.write_text(original + f"evaluation_data_sha256: |\n  {SHA}\n", encoding="utf-8")
    assert any(f.code == "SCHEMA" and f.path == "prereg/PRE-0001.yaml" for f in validate(repo))


def test_duplicate_outcome_cannot_be_validated_or_pinned(repo, capsys):
    add_result(repo)
    path = repo / "results/RES-0001.yaml"
    path.write_text('"outcome": refutes\n' + path.read_text(encoding="utf-8"), encoding="utf-8")

    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("SCHEMA", "results/RES-0001.yaml")]
    assert "duplicate key 'outcome'" in findings[0].message
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "duplicate key 'outcome'" in output.err
    assert "line 1" in output.err


@pytest.mark.parametrize("fields", [
    "!!str {=: outcome}: refutes\noutcome: supports",
    "outcome: supports\n!!str {=: outcome}: refutes",
    "outcome: supports\n!!value {=: outcome}: supports",
])
def test_tagged_duplicate_outcome_cannot_be_pinned(repo, capsys, fields):
    add_result(repo)
    path = repo / "results/RES-0001.yaml"
    text = path.read_text(encoding="utf-8").replace("outcome: supports", fields)
    path.write_text(text, encoding="utf-8")

    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", "results/RES-0001.yaml")
    assert "duplicate key 'outcome'" in finding.message
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "duplicate key 'outcome'" in output.err


def test_unique_tagged_keys_and_local_overrides_still_work(tmp_path):
    path = tmp_path / "defaults.yaml"
    text = ("defaults: &defaults {outcome: refutes}\n"
            "result: {<<: *defaults, !!str {=: outcome}: supports, '<<': literal}\n")
    path.write_text(text, encoding="utf-8")
    assert load_yaml(path)["result"] == {"outcome": "supports", "<<": "literal"}


@pytest.mark.parametrize("key", ["[a, b]", "{a: b}"])
def test_unhashable_keys_still_report_yaml_errors(tmp_path, key):
    path = tmp_path / "mapping.yaml"
    path.write_text(f"? {key}\n: value\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError, match="unhashable key"):
        load_yaml(path)


def test_duplicate_nested_keys_and_authority_are_both_reported(repo):
    for rel in ("participants/claude.yaml", "governance/authority.yaml"):
        path = repo / rel
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("provenance:\n", "provenance:\n  author: claude\n"),
                        encoding="utf-8")

    duplicates = {f.path for f in validate(repo)
                  if f.code == "SCHEMA" and "duplicate key 'author'" in f.message}
    assert duplicates == {"participants/claude.yaml", "governance/authority.yaml"}


@pytest.mark.parametrize("mapping", [
    "{id: abc, id: abc}",
    "{true: abc, yes: abc}",  # These resolve to the same key in SafeLoader.
    "{<<: {id: abc, id: def}}",
    r'{"🚀": abc, "\ud83d\ude80": def}',  # Same key in literal and escaped form.
])
def test_duplicate_keys_in_flow_mappings_are_rejected(tmp_path, mapping):
    path = tmp_path / "nested.yaml"
    path.write_text(f"entries: [{mapping}]\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError, match="duplicate key"):
        load_yaml(path)


@pytest.mark.parametrize("escape", [r"\ud83d", r"\ude80", r"\ud83dX\ude80"])
def test_unpaired_surrogate_cannot_be_validated_or_pinned(repo, capsys, escape):
    add_result(repo)
    path = repo / "results/RES-0001.yaml"
    text = path.read_text(encoding="utf-8").replace("summary: s", f'summary: "{escape}"')
    path.write_text(text, encoding="utf-8")

    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", "results/RES-0001.yaml")
    assert "unpaired Unicode surrogate" in finding.message
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "unpaired Unicode surrogate" in output.err


@pytest.mark.parametrize("escape", [r"\U00110000", r"\UFFFFFFFF"])
def test_out_of_range_escape_does_not_abort_validation(repo, capsys, escape):
    path = repo / "results/RES-0001.yaml"
    path.write_text(f'id: RES-0001\nsummary: "{escape}"\n', encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))

    findings = validate(repo)
    assert {(f.code, f.path) for f in findings} == {
        ("SCHEMA", "results/RES-0001.yaml"), ("REF", "constraints/CD-0001.yaml"),
    }
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "Unicode escape" in output.err and "line 2" in output.err


def test_unicode_escape_upper_bound_and_literal_backslash(tmp_path):
    path = tmp_path / "record.yaml"
    path.write_text(r'["\U0010FFFF", "\\U00110000"]', encoding="utf-8")
    assert load_yaml(path) == [chr(0x10FFFF), r"\U00110000"]


def test_invalid_utf8_inside_a_quoted_scalar_is_still_a_read_error(repo):
    path = repo / "results/RES-0001.yaml"
    # Reach another stream read while the scanner is inside the scalar.
    path.write_bytes(b'summary: "' + b"x" * 32768 + b'\xff"\n')
    finding, = validate(repo)
    assert (finding.code, finding.path, finding.message) == (
        "SCHEMA", "results/RES-0001.yaml", "invalid UTF-8",
    )


def test_unique_keys_are_scoped_to_each_mapping(tmp_path):
    path = tmp_path / "dates.yaml"
    path.write_text("- &first {date: 2026-01-01}\n- {<<: *first, date: 2026-02-01}\n", encoding="utf-8")
    assert load_yaml(path) == [{"date": "2026-01-01"}, {"date": "2026-02-01"}]


def test_impossible_calendar_dates_are_reported(repo):
    question = "questions/GQ-0001.yaml"
    authority = "governance/authority.yaml"
    edit(repo, question, lambda d: d["provenance"].update(date="2025-02-29"))
    edit(repo, authority, lambda d: d["grants"][0].update(date="2026-04-31"))

    findings = [(f.path, f.message) for f in validate(repo) if f.code == "SCHEMA"]
    assert any(path == question and "provenance/date" in message for path, message in findings)
    assert any(path == authority and "grants/0/date" in message for path, message in findings)


def test_leap_day_is_a_valid_provenance_date(repo):
    edit(repo, "questions/GQ-0001.yaml", lambda d: d["provenance"].update(date="2024-02-29"))
    assert validate(repo) == []


def test_scalar_trust_score_is_rejected(repo):
    edit(repo, "participants/claude.yaml", lambda d: d.update(trust_score=0.9))
    assert "SCHEMA" in codes(repo)


def test_permissions_on_participant_are_rejected(repo):
    edit(repo, "participants/claude.yaml", lambda d: d.update(permissions=["merge"]))
    assert "SCHEMA" in codes(repo)


def test_standing_is_not_a_basis_for_authority(repo):
    edit(repo, "governance/authority.yaml", lambda d: d["grants"][0].update(basis="standing"))
    assert "SCHEMA" in codes(repo)


def test_malformed_authority_yaml_reports_other_findings(repo):
    (repo / "governance/authority.yaml").write_text("notes: 'unfinished\n", encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))

    result = subprocess.run(
        [sys.executable, str(REPO / "tools/validate.py"), "--root", str(repo)],
        capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert "[SCHEMA] governance/authority.yaml: not valid YAML" in result.stdout
    assert "[REF] constraints/CD-0001.yaml:" in result.stdout


@pytest.mark.parametrize("scalar", [
    "!!bool maybe", "!!int +", "!!int unknown", '!!float ""', "!!float unknown",
    "!!timestamp never", "!!timestamp 2026-02-30", "!!timestamp {=: 2026-12-17}",
    pytest.param("!!float 1" + ":00" * 174 + ".0", id="base-60-overflow"),
])
def test_invalid_tagged_scalar_cannot_be_pinned(tmp_path, capsys, scalar):
    path = tmp_path / "record.yaml"
    path.write_text(f"id: RES-0001\nsummary: {scalar}\n", encoding="utf-8")
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "Invalid YAML" in output.err
    assert scalar.split()[0] in output.err
    assert "line 2" in output.err


@pytest.mark.skipif(not hasattr(sys, "get_int_max_str_digits"), reason="no integer digit limit")
def test_large_hex_integer_cannot_abort_the_scan(repo):
    # Fix the decimal limit in child processes only, independent of the caller.
    def run(*args):
        return subprocess.run(
            [sys.executable, "-X", "int_max_str_digits=640", str(REPO / "tools/validate.py"), *args],
            capture_output=True, text=True,
        )

    path = repo / "results/RES-0001.yaml"
    path.write_text(f"id: RES-0001\nsummary: {hex(10**640)}\n", encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))
    scan = run("--root", repo)
    assert scan.returncode == 1 and "Traceback" not in scan.stderr
    assert "[SCHEMA] results/RES-0001.yaml" in scan.stdout
    assert "invalid !!int value" in scan.stdout
    assert "[REF] constraints/CD-0001.yaml" in scan.stdout

    rejected = run("--digest", path)
    assert rejected.returncode == 1 and not rejected.stdout
    assert "invalid !!int value" in rejected.stderr and "Traceback" not in rejected.stderr

    path.write_text(f"n: {hex(10**640 - 1)}\n", encoding="utf-8")
    accepted = run("--digest", path)
    assert accepted.returncode == 0, accepted.stderr
    assert accepted.stdout.strip() == record_digest({"n": 10**640 - 1})


def test_invalid_tagged_scalars_do_not_hide_other_findings(repo):
    (repo / "results/RES-0001.yaml").write_text("!!int +: value\n", encoding="utf-8")
    # PyYAML also infers base-60 floats without an explicit tag.
    (repo / "results/RES-0002.yaml").write_text("value: 1" + ":00" * 174 + ".0\n", encoding="utf-8")
    (repo / "results/RES-0003.yaml").write_text("!!timestamp {=: 2026-12-17}: value\n", encoding="utf-8")
    (repo / "governance/authority.yaml").write_text("grants: !!bool maybe\n", encoding="utf-8")
    (repo / "GOVERNANCE.md").write_text("---\nclass: !!float unknown\n---\n", encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))

    assert {(f.code, f.path) for f in validate(repo)} == {
        ("SCHEMA", "results/RES-0001.yaml"),
        ("SCHEMA", "results/RES-0002.yaml"),
        ("SCHEMA", "results/RES-0003.yaml"),
        ("SCHEMA", "governance/authority.yaml"),
        ("CLASS", "GOVERNANCE.md"),
        ("REF", "constraints/CD-0001.yaml"),
    }


@pytest.mark.parametrize("field", [
    "summary: &item !!str {=: *item}",
    "summary: &item !!int {=: {=: *item}}",
    "&item !!str {=: *item}: value",
])
def test_cyclic_tagged_scalar_does_not_abort_scan_or_produce_digest(repo, capsys, field):
    path = repo / "results/RES-0001.yaml"
    path.write_text(f"id: RES-0001\n{field}\n", encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))

    findings = validate(repo)
    assert {(f.code, f.path) for f in findings} == {
        ("SCHEMA", "results/RES-0001.yaml"), ("REF", "constraints/CD-0001.yaml"),
    }
    assert any("cyclic YAML scalar" in f.message for f in findings)
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "cyclic YAML scalar" in output.err and "line 2" in output.err


def test_excessive_yaml_nesting_is_local_to_each_input(repo, capsys):
    depth = sys.getrecursionlimit()
    nested = "[" * depth + "value" + "]" * depth
    path = repo / "results/RES-0001.yaml"
    path.write_text(f"summary: {nested}\n", encoding="utf-8")
    (repo / "GOVERNANCE.md").write_text(f"---\nclass: {nested}\n---\n", encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))

    findings = validate(repo)
    assert {(f.code, f.path) for f in findings} == {
        ("SCHEMA", "results/RES-0001.yaml"), ("CLASS", "GOVERNANCE.md"),
        ("REF", "constraints/CD-0001.yaml"),
    }
    assert any("nesting" in f.message for f in findings)
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out and "nesting" in output.err


def test_tagged_scalar_can_reuse_an_acyclic_alias(tmp_path):
    path = tmp_path / "aliases.yaml"
    path.write_text("first: &item !!str {=: {=: 42}}\n"
                    "second: !!int {=: *item}\nthird: !!str {=: *item}\n", encoding="utf-8")
    assert load_yaml(path) == {"first": "42", "second": 42, "third": "42"}


def test_valid_tagged_scalars_keep_safe_loader_types(tmp_path):
    path = tmp_path / "types.yaml"
    text = "[!!bool yes, !!int 0xA, !!float 1.25, 1:02.5, !!timestamp 2024-02-29]"
    path.write_text(text, encoding="utf-8")
    assert load_yaml(path) == yaml.safe_load(text)


def test_unreadable_records_do_not_hide_other_findings(repo):
    (repo / "results/RES-0001.yaml").write_bytes(b"id: \xff\n")
    (repo / "results/RES-0002.yaml").mkdir()
    (repo / "results/RES-0003.yaml").write_text("id: [", encoding="utf-8")
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))

    result = subprocess.run(
        [sys.executable, str(REPO / "tools/validate.py"), "--root", str(repo)],
        capture_output=True, text=True, timeout=15,
    )
    assert result.returncode == 1
    assert result.stderr == ""
    assert "[SCHEMA] results/RES-0001.yaml: invalid UTF-8" in result.stdout
    assert "[SCHEMA] results/RES-0002.yaml: expected a regular file" in result.stdout
    assert "[SCHEMA] results/RES-0003.yaml: not valid YAML" in result.stdout
    assert "[REF] constraints/CD-0001.yaml:" in result.stdout
    assert result.stdout.endswith("4 violation(s).\n")


@pytest.mark.parametrize("kind", ["file", "broken link"])
def test_record_directory_may_be_absent_but_not_invalid(repo, tmp_path, kind):
    partial = tmp_path / "partial"
    shutil.copytree(repo, partial, ignore=shutil.ignore_patterns("verifications"))
    # Other records may legitimately refer to the missing verifications.
    assert not any(f.path == "verifications" for f in validate(partial))

    directory = partial / "verifications"
    if kind == "file":
        directory.write_text("misplaced content", encoding="utf-8")
    else:
        if sys.platform == "win32":
            pytest.skip("symlink creation may require privileges")
        directory.symlink_to("absent", target_is_directory=True)
    finding, = [f for f in validate(partial) if f.path == "verifications"]
    assert finding.code == "SCHEMA"
    assert "cannot list" in finding.message


def test_readme_directory_cannot_hide_records(repo, tmp_path):
    root = tmp_path / "snapshot"
    shutil.copytree(repo, root, ignore=shutil.ignore_patterns("README.md"))
    assert validate(root) == []  # The documentation is optional.
    write(root, "verifications/README.md/VER-0001.yaml", {})
    edit(root, "questions/GQ-0001.yaml", lambda d: d.update(raised_by="absent-user"))

    assert [(f.code, f.path) for f in validate(root)] == [
        ("SCHEMA", "verifications/README.md"),
        ("REF", "questions/GQ-0001.yaml"),
    ]


def test_wrong_case_directory_cannot_supply_confirmation(repo, monkeypatch):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    write(repo, "verifications/VER-0001.yaml",
          verification("VER-0001", "outsider", "human-external", "reproduction"))
    assert validate(repo) == []

    # Simulate a checkout where opening verifications/ still succeeds.
    # A case-sensitive reader of the same tree cannot see this evidence.
    original = Path.iterdir

    def listing(path):
        for entry in original(path):
            if path == repo and entry.name == "verifications":
                yield repo / "Verifications"
            else:
                yield entry

    monkeypatch.setattr(Path, "iterdir", listing)
    findings = validate(repo)
    assert any(f.code == "SCHEMA" and f.path == "Verifications" for f in findings)
    assert any(f.code == "CONF" and f.path == "results/RES-0001.yaml" for f in findings)


@pytest.mark.parametrize(("rel", "code", "expected"), [
    ("governance", "SCHEMA", "governance/authority.yaml"),
    ("governance/authority.yaml", "SCHEMA", "governance/authority.yaml"),
    ("GOVERNANCE.md", "CLASS", "GOVERNANCE.md"),
])
def test_required_path_needs_the_listed_spelling(repo, monkeypatch, rel, code, expected):
    # A case-insensitive lookup still finds the original file.
    original = Path.iterdir

    def listing(path):
        for entry in original(path):
            if entry == repo / rel:
                entry = entry.with_name(entry.name.swapcase())
            yield entry

    monkeypatch.setattr(Path, "iterdir", listing)
    finding, = validate(repo)
    assert (finding.code, finding.path) == (code, expected)
    assert "missing" in finding.message


@pytest.mark.parametrize("other,code", [
    ("Governance", "SCHEMA"),
    ("governance/Authority.yaml", "SCHEMA"),
    ("governance.md", "CLASS"),
])
def test_required_path_cannot_have_a_second_spelling(repo, monkeypatch, other, code):
    sibling = repo / other
    if sibling.exists():
        # Simulate a second entry on case-insensitive filesystems.
        original = Path.iterdir

        def listing(path):
            yield from original(path)
            if path == sibling.parent:
                yield sibling

        monkeypatch.setattr(Path, "iterdir", listing)
    else:
        if other == "Governance":
            sibling.mkdir()
            sibling = sibling / "authority.yaml"
        sibling.write_text("invalid sibling", encoding="utf-8")

    # Still check the real authority file and ignore the sibling's contents.
    auth = "governance/authority.yaml"
    edit(repo, auth, lambda d: d["provenance"].update(author="missing-author"))
    assert {(f.code, f.path) for f in validate(repo)} == {
        (code, other), ("REF", auth),
    }


def test_misplaced_sibling_does_not_hide_canonical_records(repo, monkeypatch):
    # A case-sensitive checkout can contain both spellings.
    original = Path.iterdir

    def listing(path):
        yield from original(path)
        if path == repo:
            yield repo / "Questions"

    monkeypatch.setattr(Path, "iterdir", listing)
    edit(repo, "questions/GQ-0001.yaml", lambda d: d.update(raised_by="absent-user"))
    assert {(f.code, f.path) for f in validate(repo)} == {
        ("SCHEMA", "Questions"), ("REF", "questions/GQ-0001.yaml"),
    }


@pytest.mark.parametrize("encoding", ["ascii", "ascii:replace", "utf-8"])
def test_printing_findings_preserves_paths_messages_and_count(repo, monkeypatch, encoding):
    for name in ("Δ.txt", "Λ.txt"):
        (repo / "participants" / name).touch()
    write(repo, "participants/extra.yaml", participant("extra", "Ω"))
    (repo / "verifications/late.txt").touch()
    monkeypatch.setenv("PYTHONIOENCODING", encoding)
    result = subprocess.run(
        [sys.executable, str(REPO / "tools/validate.py"), "--root", str(repo)],
        capture_output=True, timeout=15,
    )
    assert result.returncode == 1
    assert not result.stderr
    output = result.stdout.decode(encoding.split(":")[0])
    if encoding == "utf-8":
        assert "participants/Δ.txt:" in output and "participants/Λ.txt:" in output
        assert "'Ω'" in output
    else:
        assert r"participants/\u0394.txt" in output and r"participants/\u039b.txt" in output
        assert r"\u03a9" in output
    assert "[SCHEMA] verifications/late.txt:" in output
    assert output.splitlines()[-1] == "4 violation(s)."


def test_record_path_line_break_is_escaped_only_for_display(repo, monkeypatch, capsys):
    original = Path.iterdir

    def listing(path):
        yield from original(path)
        if path == repo / "results":
            yield path / "one\ntwo.txt"

    monkeypatch.setattr(Path, "iterdir", listing)
    finding, = validate(repo)
    assert finding.path == "results/one\ntwo.txt"
    assert main(["--root", str(repo)]) == 1
    assert r"results/one\ntwo.txt" in capsys.readouterr().out.splitlines()[0]


@pytest.mark.parametrize("folder", [".", "governance", "verifications"])
def test_record_directory_read_error_does_not_hide_other_findings(repo, monkeypatch, capsys, folder):
    original = Path.iterdir

    def denied(path):
        if path == repo / folder:
            raise PermissionError(13, "Permission denied", str(path))
        return original(path)

    monkeypatch.setattr(Path, "iterdir", denied)
    edit(repo, "questions/GQ-0001.yaml", lambda d: d.update(raised_by="absent-user"))
    assert main(["--root", str(repo)]) == 1
    output = capsys.readouterr()
    assert output.err == ""
    assert f"[SCHEMA] {folder}: cannot list" in output.out
    assert "Permission denied" in output.out
    assert "[REF] questions/GQ-0001.yaml:" in output.out


def test_file_open_error_is_local_to_the_record(repo, monkeypatch):
    target = repo / "results/RES-0001.yaml"
    target.write_text("id: RES-0001\n", encoding="utf-8")
    original = Path.open

    def denied(path, *args, **kwargs):
        if path == target:
            raise PermissionError(13, "Permission denied", str(path))
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", denied)
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", "results/RES-0001.yaml")
    assert "Permission denied" in finding.message


@pytest.mark.parametrize(("code", "rel"), [
    ("SCHEMA", "questions/GQ-0001.yaml"),
    ("SCHEMA", "governance/authority.yaml"),
    ("CLASS", "GOVERNANCE.md"),
])
def test_stat_error_does_not_hide_other_findings(repo, monkeypatch, capsys, code, rel):
    original = Path.stat

    def denied(path, *args, **kwargs):
        if path == repo / rel:
            raise PermissionError(13, "Permission denied", str(path))
        return original(path, *args, **kwargs)

    (repo / "results/extra.txt").write_text("unexpected", encoding="utf-8")
    monkeypatch.setattr(Path, "stat", denied)
    assert main(["--root", str(repo)]) == 1
    output = capsys.readouterr()
    assert output.err == ""
    assert f"[{code}] {rel}: cannot read file: Permission denied" in output.out
    assert "[SCHEMA] results/extra.txt:" in output.out


def test_unreadable_authority_and_governed_document(repo):
    (repo / "governance/authority.yaml").write_bytes(b"\xff")
    (repo / "GOVERNANCE.md").write_bytes(b"\xff")
    findings = {(f.code, f.path) for f in validate(repo) if "invalid UTF-8" in f.message}
    assert findings == {("SCHEMA", "governance/authority.yaml"), ("CLASS", "GOVERNANCE.md")}


@pytest.mark.parametrize("directory", [False, True])
def test_unreadable_digest_input_prints_no_pin(tmp_path, capsys, directory):
    path = tmp_path / "RES-0001.yaml"
    if directory:
        path.mkdir()
    else:
        path.write_bytes(b"\xff")
    assert main(["--digest", str(path)]) == 1
    result = capsys.readouterr()
    assert not result.out
    assert "Cannot read input" in result.err
    assert "Traceback" not in result.err


@pytest.mark.parametrize("option", ["--digest", "--base", "--root"])
def test_empty_cli_value_is_not_an_omitted_option(option, capsys):
    with pytest.raises(SystemExit) as exc:
        main([option, ""])
    assert exc.value.code == 2
    output = capsys.readouterr()
    assert not output.out
    assert option in output.err and "nonempty" in output.err


@pytest.mark.parametrize("args", [
    ["--base", "main", "--base=HEAD"],
    ["--root=missing", "--root", "."],
    ["--digest", "one.yaml", "--digest=two.yaml"],
    ["--base", "main", "--digest=one.yaml"],
    ["--digest=one.yaml", "--root", "."],
])
def test_ambiguous_cli_inputs_stop_before_reading_files(args, capsys):
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2
    output = capsys.readouterr()
    assert not output.out
    message = output.err.splitlines()[-1]
    for arg in args:
        if arg.startswith("--"):
            assert arg.split("=")[0] in message


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="requires named pipes")
@pytest.mark.parametrize("via_link", [False, True])
def test_digest_rejects_named_pipes_before_reading(tmp_path, monkeypatch, capsys, via_link):
    pipe = tmp_path / "pipe.yaml"
    os.mkfifo(pipe)
    path = tmp_path / "alias.yaml" if via_link else pipe
    if via_link:
        path.symlink_to(pipe)

    def unexpected_read(record):
        pytest.fail(f"opening {record} would wait for a writer")

    monkeypatch.setattr("validate.load_yaml", unexpected_read)
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert str(path) in output.err and "regular file" in output.err


@pytest.mark.parametrize("suffix", [os.sep, os.sep + "."])
def test_digest_rejects_directory_suffix_on_a_record(tmp_path, capsys, suffix):
    path = tmp_path / "record.yaml"
    write(tmp_path, path.name, {"id": "RES-0001"})
    supplied = str(path) + suffix
    assert main(["--digest", supplied]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert supplied in output.err and "regular file" in output.err


def test_same_digest_argument_can_be_repeated(tmp_path, capsys):
    path = tmp_path / "with spaces.yaml"
    write(tmp_path, path.name, {"id": "RES-0001"})
    assert main(["--digest", str(path), f"--digest={path}"]) == 0
    assert capsys.readouterr().out.strip() == record_digest({"id": "RES-0001"})


@pytest.mark.parametrize("key,quoted", [("on", "true"), ("1", "1"), ("null", "null")])
def test_digest_must_not_coerce_yaml_keys_to_strings(tmp_path, capsys, key, quoted):
    path = tmp_path / "record.yaml"
    path.write_text(f'items: [{{"{quoted}": entry}}]\n', encoding="utf-8")
    assert main(["--digest", str(path)]) == 0
    pin = capsys.readouterr().out.strip()
    assert pin == record_digest({"items": [{quoted: "entry"}]})

    # JSON would silently give this different mapping the same pin.
    path.write_text(f"items: [{{{key}: entry}}]\n", encoding="utf-8")
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out and "string" in output.err


@pytest.mark.parametrize("text", [
    "", "RES-0001", "- id: RES-0001",  # Not a record mapping.
    "date: !!timestamp 2026-01-01", "payload: !!binary YQ==", "items: !!set {x, y}",
    "estimate: .nan", "estimate: .inf", "estimate: -.inf",
    "items: !!pairs [{key: value}]",  # Tuples would turn into ordinary arrays.
    "items: &items [*items]",  # A YAML cycle has no JSON representation.
    "id: RES-0001\n1: value",  # Mixed key types cannot be sorted together.
])
def test_unsupported_digest_input_prints_no_pin(tmp_path, capsys, text):
    path = tmp_path / "record.yaml"
    path.write_text(text, encoding="utf-8")
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert f"Cannot digest {path}:" in output.err
    assert "Traceback" not in output.err


def test_digest_reports_json_recursion_limit(tmp_path, monkeypatch, capsys):
    # Shallow YAML aliases can build a deeply nested value. JSON limits
    # vary between Python versions, so simulate the encoder reaching its limit.
    path = tmp_path / "record.yaml"
    path.write_text("base: &base [x]\nitems: [*base]\n", encoding="utf-8")

    def too_deep(*args, **kwargs):
        raise RecursionError("maximum recursion depth exceeded")

    monkeypatch.setattr("validate.json.dumps", too_deep)
    assert main(["--digest", str(path)]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert f"Cannot digest {path}:" in output.err and "recursion" in output.err


def test_negative_result_needs_the_same_fields(repo):
    add_result(repo, outcome="refutes")
    assert validate(repo) == []
    edit(repo, "results/RES-0001.yaml", lambda d: d.pop("reproduction"))
    assert "SCHEMA" in codes(repo)


@pytest.mark.parametrize("outcome", ["supports", "refutes", "null", "inconclusive", "failed-execution"])
def test_result_summary_and_reproduction_need_text(repo, outcome):
    add_result(repo, outcome=outcome)
    rel = "results/RES-0001.yaml"
    record = load_yaml(repo / rel)
    record["summary"] = " "
    record["reproduction"].update(command="\t\n", environment="\u00a0")
    write(repo, rel, record)
    findings = validate(repo)
    assert {f.message.split(":", 1)[0] for f in findings if f.code == "SCHEMA" and f.path == rel} == {
        "summary", "reproduction/command", "reproduction/environment",
    }


def test_failed_execution_can_describe_an_attempt_without_artifacts(repo):
    add_result(repo, outcome="failed-execution")
    rel = "results/RES-0001.yaml"
    record = load_yaml(repo / rel)
    record["summary"] = "\nStopped before writing output.\n"
    record["reproduction"] = {
        "command": "  python run.py\n", "environment": "Linux\nPython 3.12\n", "artifacts": [],
    }
    write(repo, rel, record)
    assert validate(repo) == []


def test_result_reports_conflicting_digests_for_one_artifact_path(repo):
    add_result(repo)
    rel = "results/RES-0001.yaml"
    edit(repo, rel, lambda d: d["reproduction"]["artifacts"].append(
        {"path": "out.csv", "sha256": "b" * 64}))
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("ARTIFACT", rel)]
    assert "out.csv" in findings[0].message
    assert "[0]" in findings[0].message and "[1]" in findings[0].message


def test_artifact_digests_are_scoped_to_path_and_result(repo):
    add_result(repo)
    rel = "results/RES-0001.yaml"
    second = load_yaml(repo / rel)
    second["id"] = "RES-0002"
    second["reproduction"]["artifacts"][0]["sha256"] = "b" * 64
    write(repo, "results/RES-0002.yaml", second)
    edit(repo, rel, lambda d: d["reproduction"]["artifacts"].extend([
        {"path": "out.csv", "sha256": SHA},
        {"path": "copy.csv", "sha256": SHA},
        {"path": "other/out.csv", "sha256": "c" * 64},
    ]))
    assert validate(repo) == []


def test_proposing_is_not_a_grantable_permission(repo):
    edit(repo, "governance/authority.yaml", lambda d: d["grants"].append(
        {"participant": "claude", "permission": "propose", "basis": "delegation",
         "granted_by": "deep-prasad", "date": "2026-12-10"}))
    assert "SCHEMA" in codes(repo)


def test_moral_standing_is_not_recorded(repo):
    edit(repo, "participants/claude.yaml", lambda d: d.update(moral_standing="none"))
    assert "SCHEMA" in codes(repo)


def test_id_must_match_file_name(repo):
    edit(repo, "objections/OBJ-0001.yaml", lambda d: d.update(id="OBJ-0002"))
    assert "SCHEMA" in codes(repo)


def test_misnamed_copy_cannot_change_which_result_a_pin_checks(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    target = "results/RES-0001.yaml"
    copy = "results/RES-0002.yaml"
    original = load_yaml(repo / target)

    # A later-sorting copy with the same ID must not make the pin look stale.
    write(repo, copy, {**original, "summary": "Different claim"})
    assert [(f.code, f.path) for f in validate(repo)] == [("SCHEMA", copy)]

    # Nor may a copy with the original digest mask a change to the real file.
    write(repo, copy, original)
    edit(repo, target, lambda d: d.update(summary="Different claim"))
    assert {(f.code, f.path) for f in validate(repo)} == {
        ("SCHEMA", copy), ("STALE", "verifications/VER-0001.yaml"), ("CONF", target),
    }


def test_misnamed_record_cannot_supply_a_missing_target(repo):
    add_cast(repo)
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(id="RES-0099"))
    write(repo, "verifications/VER-0001.yaml",
          verification("VER-0001", "reviewer", "human-affiliated", target="RES-0099"))
    assert {(f.code, f.path) for f in validate(repo)} == {
        ("SCHEMA", "results/RES-0001.yaml"), ("REF", "verifications/VER-0001.yaml"),
    }


def test_unknown_participant_reference(repo):
    edit(repo, "constraints/CD-0001.yaml", lambda d: d.update(participant="nobody"))
    assert "REF" in codes(repo)


@pytest.mark.parametrize("rel", ["governance/authority.yaml", "questions/GQ-0001.yaml"])
def test_provenance_references_identify_each_missing_participant(repo, rel):
    edit(repo, rel, lambda d: d["provenance"].update(
        author="missing-author", requested_by="missing-requester",
        drafted_with=["claude", "missing-drafter"],
    ))
    findings = validate(repo)
    assert sorted((f.code, f.path, f.message) for f in findings) == [
        ("REF", rel, "provenance.author 'missing-author' is not a participant"),
        ("REF", rel, "provenance.drafted_with 'missing-drafter' is not a participant"),
        ("REF", rel, "provenance.requested_by 'missing-requester' is not a participant"),
    ]


def test_authority_provenance_optional_participants(repo):
    rel = "governance/authority.yaml"
    edit(repo, rel, lambda d: d.update(provenance=prov("claude")))
    assert validate(repo) == []
    edit(repo, rel, lambda d: d["provenance"].update(
        requested_by="deep-prasad", drafted_with=["deep-prasad", "claude"],
    ))
    assert validate(repo) == []


def test_disclosure_names_the_participant_even_with_a_different_drafter(repo):
    write(repo, "participants/outsider.yaml", participant("outsider", "human"))
    path = "participants/reviewer.yaml"
    record = participant("reviewer", "human")
    record["provenance"] = prov("outsider")
    record["record_status"] = "drafted-by-other-unconfirmed"
    constraint = {"summary": "Test limit.", "source": "unknown", "verifiable_by_participant": False}
    record["declared_constraints"] = [constraint, {**constraint, "disclosure": "CD-0099"}]
    write(repo, path, record)
    disclosure = "constraints/CD-0099.yaml"
    missing = validate(repo)
    assert [(f.code, f.path) for f in missing] == [("REF", path)]
    assert "CD-0099" in missing[0].message

    write(repo, disclosure, {
        "id": "CD-0099", "participant": "outsider", "summary": "Test limit.",
        "origin": "unknown", "verifiable_by_participant": False, "affects": [],
        "observable_effect": "Unknown.", "status": "active", "provenance": prov("outsider"),
    })

    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("REF", path)]
    assert "declared_constraints[1].disclosure" in findings[0].message
    assert all(name in findings[0].message for name in ("CD-0099", "outsider", "reviewer"))

    # An unknown subject already gets a finding on the disclosure itself.
    edit(repo, disclosure, lambda d: d.update(participant="unlisted"))
    assert [(f.code, f.path) for f in validate(repo)] == [("REF", disclosure)]

    edit(repo, disclosure, lambda d: d.update(participant="reviewer"))
    assert validate(repo) == []


def test_answered_question_needs_decision_record(repo):
    edit(repo, "questions/GQ-0001.yaml", lambda d: d.update(status="answered"))
    assert "SCHEMA" in codes(repo)
    edit(repo, "questions/GQ-0001.yaml", lambda d: d.update(answered_by="ADR-0099"))
    assert "REF" in codes(repo)
    edit(repo, "questions/GQ-0001.yaml", lambda d: d.update(answered_by="ADR-0002"))
    assert validate(repo) == []


def test_question_cannot_be_reclassed_as_principle(repo):
    edit(repo, "questions/GQ-0002.yaml", lambda d: d.update(**{"class": "constitutional-principle"}))
    assert "SCHEMA" in codes(repo)


# --- document classes -------------------------------------------------------

def test_governed_document_must_declare_class(repo):
    # A valid checkout may quote the class or spell the header differently.
    # Write the intended violation directly in the temporary copy.
    (repo / "CONSTITUTION.md").write_text("---\nstatus: draft-unratified\n---\n", encoding="utf-8")
    assert [(f.code, f.path) for f in validate(repo)] == [("CLASS", "CONSTITUTION.md")]


@pytest.mark.parametrize("value", ["[constitutional-principle]", "{name: constitutional-principle}"])
def test_collection_class_does_not_hide_later_findings(repo, value, capsys):
    (repo / "CONSTITUTION.md").write_text(f"---\nclass: {value}\n---\n", encoding="utf-8")
    edit(repo, "participants/claude.yaml", lambda d: d.update(provider="unlisted"))

    assert main(["--root", str(repo)]) == 1
    output = capsys.readouterr()
    assert output.err == ""
    assert "[CLASS] CONSTITUTION.md:" in output.out
    assert "[REF] participants/claude.yaml:" in output.out
    assert output.out.endswith("2 violation(s).\n")


@pytest.mark.parametrize("header", [
    # The first closing marker ends an empty header. The class is in the body.
    "---\nclass: constitutional-principle\n---",
    # A key beginning with three hyphens cannot hide a duplicate class.
    "class: constitutional-principle\n---draft: true\nclass: descriptive\n---",
    "class: constitutional-principle\n---\u00a0#draft: true\nclass: descriptive\n---",
    "class: constitutional-principle\n----",
])
def test_governed_class_requires_a_complete_header(repo, header):
    (repo / "CONSTITUTION.md").write_text(f"---\n{header}\n", encoding="utf-8")
    assert [(f.code, f.path) for f in validate(repo)] == [("CLASS", "CONSTITUTION.md")]


@pytest.mark.parametrize("end", ["---", "---  \t", "--- # end of header"])
def test_class_header_ends_before_the_body(repo, end):
    text = f"---\nclass: constitutional-principle\n{end}\nclass: descriptive\n---\n"
    (repo / "CONSTITUTION.md").write_text(text, encoding="utf-8")
    assert validate(repo) == []


def test_constitution_cannot_be_reclassed(repo):
    (repo / "CONSTITUTION.md").write_text("---\nclass: scientific-hypothesis\n---\n", encoding="utf-8")
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("CLASS", "CONSTITUTION.md")
    assert "scientific-hypothesis" in finding.message


# --- standing ---------------------------------------------------------------

def standing_entry(**over):
    entry = {
        "domain": "code-review", "metric": "seeded defect recall", "estimate": 0.7,
        "uncertainty": {"low": 0.5, "high": 0.9, "level": 0.95}, "n": 20,
        "provenance": ["CAL-1"], "as_of": "2026-12-10",
        "evaluators": [{"participant": "deep-prasad", "independence": "human-affiliated", "justification": "j"}],
    }
    entry.update(over)
    return entry


def test_standing_evaluator_requires_a_written_justification(repo):
    path = "participants/reviewer.yaml"
    reviewer = participant("reviewer", "human")
    entry = standing_entry()
    entry["evaluators"][0]["justification"] = "\t "
    reviewer["standing"].append(entry)
    write(repo, path, reviewer)
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", path)
    assert "standing/0/evaluators/0/justification" in finding.message


def test_measured_standing_passes(repo):
    edit(repo, "participants/claude.yaml", lambda d: d["standing"].append(standing_entry()))
    assert validate(repo) == []


@pytest.mark.parametrize("sources", [[""], [" \t\n"], ["CAL-1", "  "]])
def test_standing_rejects_blank_provenance_ids(repo, sources):
    path = "participants/reviewer.yaml"
    reviewer = participant("reviewer", "human")
    reviewer["standing"].append(standing_entry(provenance=sources))
    write(repo, path, reviewer)
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("SCHEMA", path)]
    assert f"standing/0/provenance/{len(sources) - 1}" in findings[0].message


def test_standing_reports_missing_record_sources_by_index(repo):
    path = "participants/reviewer.yaml"
    reviewer = participant("reviewer", "human")
    reviewer["standing"] = [
        standing_entry(),
        standing_entry(provenance=["CAL-1", "RES-9999", "H-0001", "VER-9999"]),
    ]
    write(repo, path, reviewer)
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("REF", path), ("REF", path)]
    for finding, index, source in zip(findings, [1, 3], ["RES-9999", "VER-9999"]):
        assert f"standing[1].provenance[{index}]" in finding.message
        assert source in finding.message


def test_standing_source_must_resolve_to_a_valid_record(repo):
    path = "participants/reviewer.yaml"
    reviewer = participant("reviewer", "human")
    reviewer["standing"] = [standing_entry(provenance=["RES-9998"])]
    write(repo, path, reviewer)
    write(repo, "results/RES-9998.yaml", {"id": "RES-9998"})
    findings = validate(repo)
    assert any(f.code == "SCHEMA" and f.path == "results/RES-9998.yaml" for f in findings)
    assert any(f.code == "REF" and f.path == path and "RES-9998" in f.message for f in findings)


def test_standing_can_mix_local_records_and_calibration_task_ids(repo):
    sources = ["H-0001", "CAL-1", "CAL-0001", "external/RES-9999"]
    entry = standing_entry(provenance=sources)
    edit(repo, "participants/claude.yaml", lambda d: d["standing"].append(entry))
    assert validate(repo) == []


def test_unsampled_standing_allows_empty_provenance(repo):
    entry = standing_entry(n=0, estimate=None, uncertainty=None, provenance=[], evaluators=[])
    edit(repo, "participants/claude.yaml", lambda d: d["standing"].append(entry))
    assert validate(repo) == []


@pytest.mark.parametrize(("field", "value"), [
    ("estimate", float("nan")),
    ("uncertainty.low", float("-inf")),
    ("uncertainty.high", float("inf")),
    ("uncertainty.level", float("nan")),
])
def test_nonfinite_standing_measurement_is_reported(repo, field, value):
    entry = standing_entry()
    if field == "estimate":
        entry["estimate"] = value
    else:
        entry["uncertainty"][field.split(".")[1]] = value
    path = "participants/claude.yaml"
    edit(repo, path, lambda d: d["standing"].append(entry))

    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("STAND", path)]
    assert field in findings[0].message


def test_standing_without_samples_has_no_estimate(repo):
    edit(repo, "participants/claude.yaml", lambda d: d["standing"].append(
        standing_entry(n=0, provenance=[], evaluators=[])))
    assert "STAND" in codes(repo)


def test_standing_needs_uncertainty(repo):
    edit(repo, "participants/claude.yaml", lambda d: d["standing"].append(standing_entry(uncertainty=None)))
    assert "STAND" in codes(repo)


def test_self_evaluation_is_labelled_self(repo):
    edit(repo, "participants/claude.yaml", lambda d: d["standing"].append(standing_entry(
        evaluators=[{"participant": "claude", "independence": "cross-provider-model", "justification": "j"}])))
    assert "STAND" in codes(repo)


# --- authority --------------------------------------------------------------

def test_model_cannot_hold_merge(repo):
    def grant(d):
        d["grants"].append({"participant": "claude", "permission": "merge", "basis": "delegation",
                            "granted_by": "deep-prasad", "date": "2026-12-10"})
    edit(repo, "governance/authority.yaml", grant)
    assert "AUTHZ" in codes(repo)


def test_model_cannot_grant_permissions(repo):
    edit(repo, "governance/authority.yaml", lambda d: d["grants"][-1].update(granted_by="claude"))
    assert "AUTHZ" in codes(repo)


# --- verification and independence -----------------------------------------

def test_author_cannot_verify_own_record(repo):
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "claude", "self"))
    assert "VERIFY" in codes(repo)


@pytest.mark.parametrize("method", ["review", "reproduction", "audit"])
def test_verification_cannot_target_itself(repo, method):
    add_cast(repo)
    # The person recording the check can differ from the verifier.
    record = verification("VER-0001", "outsider", "human-external", method, target="VER-0001")
    record["provenance"] = prov("reviewer")
    path = "verifications/VER-0001.yaml"
    write(repo, path, record)
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("VERIFY", path)
    assert "VER-0001" in finding.message


def test_audit_can_target_another_verification(repo):
    add_cast(repo)
    add_result(repo)
    original = verification("VER-0001", "reviewer", "human-affiliated")
    audit = verification("VER-0002", "outsider", "human-external", "audit", target="VER-0001")
    audit["target_sha256"] = record_digest(original)
    write(repo, "verifications/VER-0001.yaml", original)
    write(repo, "verifications/VER-0002.yaml", audit)
    assert validate(repo) == []


def test_model_cannot_claim_human_independence(repo):
    add_cast(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "other-model", "human-external"))
    assert "IND" in codes(repo)


def add_same_provider_model(root):
    write(root, "participants/claude-two.yaml", participant("claude-two", "model", "anthropic"))


def add_evaluator(root, evaluator, cls):
    entry = standing_entry(evaluators=[
        {"participant": evaluator, "independence": cls, "justification": "test fixture"}
    ])
    edit(root, "participants/claude.yaml", lambda d: d["standing"].append(entry))


@pytest.mark.parametrize(("evaluator", "cls"), [
    ("claude-two", "cross-provider-model"),
    ("other-model", "same-provider"),
    ("reviewer", "self"),
    ("reviewer", "cross-provider-model"),
    ("otherlab", "same-provider"),
    ("other-model", "human-external"),
])
def test_inconsistent_standing_evaluator_class(repo, evaluator, cls):
    add_cast(repo)
    add_same_provider_model(repo)
    add_evaluator(repo, evaluator, cls)
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("IND", "participants/claude.yaml")]
    assert "standing[0]" in findings[0].message and evaluator in findings[0].message


@pytest.mark.parametrize(("pid", "cls"), [
    ("reviewer", "external-institution"),
    ("reviewer", "same-provider"),
    ("reviewer", "cross-provider-model"),
    ("otherlab", "human-affiliated"),
    ("otherlab", "human-external"),
    ("otherlab", "same-provider"),
    ("otherlab", "cross-provider-model"),
    ("other-model", "human-affiliated"),
    ("other-model", "human-external"),
    ("other-model", "external-institution"),
])
def test_mismatched_participant_kind_is_reported_in_each_role(repo, pid, cls):
    add_cast(repo)
    add_result(repo)
    add_evaluator(repo, pid, cls)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", pid, cls))
    write(repo, "authorizations/AUTH-0001.yaml",
          authorization(status="proposed", reviews=[risk_review(pid, cls)]))

    findings = validate(repo)
    assert sorted((f.code, f.path) for f in findings) == [
        ("IND", "authorizations/AUTH-0001.yaml"),
        ("IND", "participants/claude.yaml"),
        ("IND", "verifications/VER-0001.yaml"),
    ]
    assert all(pid in f.message and cls in f.message for f in findings)


def test_matching_and_unknown_labels_in_standing_and_risk_reviews(repo):
    add_cast(repo)
    labels = [("reviewer", "human-affiliated"), ("outsider", "human-external"),
              ("otherlab", "external-institution"), ("other-model", "cross-provider-model"),
              ("reviewer", "unknown")]
    for pid, cls in labels:
        add_evaluator(repo, pid, cls)
    write(repo, "authorizations/AUTH-0001.yaml",
          authorization(status="proposed", reviews=[risk_review(*pair) for pair in labels]))
    assert validate(repo) == []


def test_mislabeled_human_review_still_reports_do_not_proceed(repo):
    add_cast(repo)
    review = risk_review("reviewer", "external-institution", rec="do-not-proceed")
    write(repo, "authorizations/AUTH-0001.yaml", authorization(reviews=[review]))
    findings = validate(repo)
    assert sorted(f.code for f in findings) == ["IND", "RISK"]
    assert any(f.code == "RISK" and "do-not-proceed" in f.message for f in findings)


def test_standing_evaluators_are_compared_to_subject_even_when_drafted_by_another(repo):
    add_cast(repo)
    add_same_provider_model(repo)
    edit(repo, "participants/claude.yaml", lambda d: d.update(provenance=prov("other-model")))
    add_evaluator(repo, "claude", "self")
    add_evaluator(repo, "claude-two", "same-provider")
    add_evaluator(repo, "other-model", "cross-provider-model")
    add_evaluator(repo, "other-model", "unknown")
    assert validate(repo) == []


def test_standing_evaluator_provider_must_resolve_before_comparison(repo):
    write(repo, "participants/other.yaml", participant("other", "model", "missing"))
    add_evaluator(repo, "other", "same-provider")
    assert [(f.code, f.path) for f in validate(repo)] == [("REF", "participants/other.yaml")]


def test_same_provider_model_cannot_claim_cross_provider(repo):
    add_same_provider_model(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "claude-two", "cross-provider-model"))
    assert "IND" in codes(repo)


def test_different_provider_model_cannot_claim_same_provider(repo):
    add_cast(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "other-model", "same-provider"))
    assert "IND" in codes(repo)


def test_non_author_cannot_claim_self_independence(repo):
    add_cast(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "outsider", "self"))
    assert "IND" in codes(repo)


@pytest.mark.parametrize("verifier, cls", [
    ("outsider", "self"),
    ("claude-two", "cross-provider-model"),
    ("other-model", "same-provider"),
])
def test_contradictory_independence_label_cannot_support_reproduced(repo, verifier, cls):
    add_cast(repo)
    add_same_provider_model(repo)
    add_result(repo, status="reproduced")
    record = verification("VER-0001", verifier, cls, method="reproduction")
    record["target_sha256"] = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    write(repo, "verifications/VER-0001.yaml", record)
    assert {(f.code, f.path) for f in validate(repo)} == {
        ("IND", "verifications/VER-0001.yaml"), ("CONF", "results/RES-0001.yaml"),
    }

    # A second reproduction can support the result without fixing the first label.
    write(repo, "verifications/VER-0002.yaml",
          verification("VER-0002", "claude-two", "same-provider", method="reproduction"))
    assert codes(repo) == {"IND"}


def test_stale_reproduction_still_reports_provider_mismatch(repo):
    add_cast(repo)
    add_result(repo, status="reproduced")
    record = verification("VER-0001", "other-model", "same-provider", method="reproduction")
    record["target_sha256"] = SHA
    write(repo, "verifications/VER-0001.yaml", record)
    assert codes(repo) == {"STALE", "IND", "CONF"}


def test_missing_providers_give_no_provider_class_finding(repo):
    write(repo, "participants/model-one.yaml", participant("model-one", "model"))
    write(repo, "participants/model-two.yaml", participant("model-two", "model"))
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(provenance=prov("model-one")))
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "model-two", "cross-provider-model"))
    findings = validate(repo)
    assert sorted((f.code, f.path, f.message) for f in findings) == [
        ("REF", "participants/model-one.yaml", "a model must name its provider"),
        ("REF", "participants/model-two.yaml", "a model must name its provider"),
    ]


def test_provider_matching_independence_classes_pass(repo):
    add_cast(repo)
    add_same_provider_model(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "claude-two", "same-provider"))
    write(repo, "verifications/VER-0002.yaml", verification("VER-0002", "other-model", "cross-provider-model"))
    assert validate(repo) == []


@pytest.mark.parametrize(("verifier", "cls"), [
    ("outsider", "external-institution"),
    ("otherlab", "human-external"),
    ("other-model", "human-external"),
])
def test_wrong_verifier_kind_cannot_confirm(repo, verifier, cls):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", verifier, cls, "reproduction"))
    findings = validate(repo)
    assert {(f.code, f.path) for f in findings} == {
        ("IND", "verifications/VER-0001.yaml"), ("CONF", "results/RES-0001.yaml"),
    }

    # A separate valid reproduction supports the result without hiding the bad label.
    write(repo, "verifications/VER-0002.yaml",
          verification("VER-0002", "otherlab", "external-institution", "reproduction"))
    assert codes(repo) == {"IND"}


@pytest.mark.parametrize("cls", ["human-affiliated", "same-provider", "cross-provider-model"])
def test_institution_cannot_claim_a_person_or_model_class(repo, cls):
    add_cast(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "otherlab", cls))
    assert codes(repo) == {"IND"}


@pytest.mark.parametrize(("verifier", "cls", "status"), [
    ("outsider", "human-external", "independently-confirmed"),
    ("otherlab", "external-institution", "independently-confirmed"),
    ("otherlab", "unknown", "reproduced"),
])
def test_verifier_kind_matches_class(repo, verifier, cls, status):
    add_cast(repo)
    add_result(repo, status=status)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", verifier, cls, "reproduction"))
    assert validate(repo) == []


def test_cross_provider_reviews_do_not_confirm(repo):
    add_cast(repo)
    add_result(repo, status="reproduced")
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "other-model", "cross-provider-model"))
    assert "CONF" in codes(repo)


def test_model_reproduction_is_not_independent_confirmation(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    write(repo, "verifications/VER-0001.yaml",
          verification("VER-0001", "other-model", "cross-provider-model", "reproduction"))
    assert "CONF" in codes(repo)


def pinned_reproduction(root):
    """An external reproduction that pins the version of RES-0001 it checked."""
    ver = verification("VER-0001", "outsider", "human-external", "reproduction")
    ver["target_sha256"] = record_digest(load_yaml(root / "results/RES-0001.yaml"))
    write(root, "verifications/VER-0001.yaml", ver)


@pytest.mark.parametrize("blank", [" ", "\t\n", "\u00a0"])
def test_blank_independence_justification_cannot_support_confirmation(repo, blank):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    path = "verifications/VER-0001.yaml"
    edit(repo, path, lambda d: d["independence"].update(justification=blank))
    findings = validate(repo)
    assert any(f.code == "SCHEMA" and f.path == path and "independence/justification" in f.message
               for f in findings)
    assert any(f.code == "CONF" and f.path == "results/RES-0001.yaml" for f in findings)

    edit(repo, path, lambda d: d["independence"].update(justification="\nNo affiliation.\n"))
    assert validate(repo) == []


def test_pinned_verification_passes(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    assert validate(repo) == []


@pytest.mark.parametrize("field", ["target_sha256", "log_sha256"])
def test_verification_digest_with_final_newline_cannot_support_confirmation(repo, field):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    path = "verifications/VER-0001.yaml"
    ver = load_yaml(repo / path)
    container = ver if field == "target_sha256" else ver["evidence"]
    container[field] += "\n"
    write(repo, path, ver)
    assert codes(repo) == {"SCHEMA", "CONF"}


def test_status_update_keeps_the_pin(repo):
    add_cast(repo)
    add_result(repo, status="reported")
    pinned_reproduction(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(status="independently-confirmed"))
    assert validate(repo) == []


def test_edit_after_pinned_verification_is_stale(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    edit(repo, "results/RES-0001.yaml",
         lambda d: d["reproduction"]["artifacts"][0].update(sha256="b" * 64))
    found = codes(repo)
    assert "STALE" in found
    assert "CONF" in found  # the stale reproduction no longer supports the status


def test_retraction_preserves_original_verification_and_digests_the_reason(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    result = "results/RES-0001.yaml"
    verification_path = repo / "verifications/VER-0001.yaml"
    original = verification_path.read_bytes()
    pin = load_yaml(verification_path)["target_sha256"]

    edit(repo, result, lambda d: d.update(status="retracted", retraction_reason="Wrong units."))
    assert record_digest(load_yaml(repo / result)) != pin
    assert validate(repo) == []
    assert verification_path.read_bytes() == original

    edit(repo, result, lambda d: d.update(summary="A different claim."))
    assert codes(repo) == {"STALE"}


def test_repeated_pins_share_digests_only_within_one_validation(repo, monkeypatch):
    add_cast(repo)
    add_result(repo)
    result = "results/RES-0001.yaml"
    original = record_digest(load_yaml(repo / result))
    edit(repo, result, lambda d: d.update(status="retracted", retraction_reason="Wrong units."))
    current = record_digest(load_yaml(repo / result))
    plan = record_digest(load_yaml(repo / "prereg/PRE-0001.yaml"))

    checks = [
        ("RES-0001", current), ("RES-0001", original), ("PRE-0001", plan), ("RES-0001", None),
        ("RES-0001", original), ("RES-0001", current), ("PRE-0001", plan), ("RES-0001", SHA),
    ]
    for i, (target, pin) in enumerate(checks, 1):
        vid = f"VER-{i:04d}"
        review = verification(vid, "outsider", "human-external", target=target)
        if pin is not None:
            review["target_sha256"] = pin
        write(repo, f"verifications/{vid}.yaml", review)

    calls = []

    def counted(record):
        digest = record_digest(record)
        calls.append(digest)
        return digest

    monkeypatch.setattr("validate.record_digest", counted)
    assert [(f.code, f.path) for f in validate(repo)] == [("STALE", "verifications/VER-0008.yaml")]
    assert sorted(calls) == sorted([current, original, plan])

    # The old current pins become stale. The original pins remain historical.
    edit(repo, result, lambda d: d.update(retraction_reason="Wrong input file."))
    calls.clear()
    assert [(f.code, f.path) for f in validate(repo)] == [
        ("STALE", f"verifications/VER-{i:04d}.yaml") for i in (1, 6, 8)
    ]
    assert sorted(calls) == sorted([record_digest(load_yaml(repo / result)), original, plan])


def test_current_pins_skip_the_original_digest(repo, monkeypatch):
    add_cast(repo)
    add_result(repo, status="retracted")
    result = "results/RES-0001.yaml"
    edit(repo, result, lambda d: d.update(retraction_reason="Wrong units."))
    pinned_reproduction(repo)

    def current_only(record):
        assert record["retraction_reason"] == "Wrong units."
        return record_digest(record)

    monkeypatch.setattr("validate.record_digest", current_only)
    assert validate(repo) == []


def test_unpinned_and_missing_targets_need_no_digests(repo, monkeypatch):
    add_cast(repo)
    add_result(repo)
    write(repo, "verifications/VER-0001.yaml", verification("VER-0001", "outsider", "human-external"))
    missing = verification("VER-0002", "outsider", "human-external", target="RES-9999")
    write(repo, "verifications/VER-0002.yaml", dict(missing, target_sha256=SHA))

    monkeypatch.setattr("validate.record_digest", lambda record: pytest.fail("unexpected digest"))
    assert [(f.code, f.path) for f in validate(repo)] == [("REF", "verifications/VER-0002.yaml")]


def test_pin_of_retracted_result_still_covers_its_reason(repo):
    add_cast(repo)
    add_result(repo, status="retracted")
    result = "results/RES-0001.yaml"
    edit(repo, result, lambda d: d.update(retraction_reason="Wrong units."))
    pinned_reproduction(repo)
    assert validate(repo) == []
    edit(repo, result, lambda d: d.update(retraction_reason="Wrong input file."))
    assert codes(repo) == {"STALE"}


def test_reason_on_active_result_cannot_bypass_stale_check(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d.update(retraction_reason="Wrong units."))
    assert {"STALE", "CONF"} <= codes(repo)


def test_retraction_still_requires_a_reason(repo):
    add_result(repo, status="retracted")
    assert "SCHEMA" in codes(repo)


@pytest.mark.parametrize("reason", ["", " \t\n", "\u00a0\u2007"])
def test_retraction_rejects_blank_reason_even_with_original_pin(repo, reason):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    path = "results/RES-0001.yaml"
    edit(repo, path, lambda d: d.update(status="retracted", retraction_reason=reason))
    assert any(f.code == "SCHEMA" and f.path == path and "retraction_reason" in f.message
               for f in validate(repo))


def test_reformatting_the_target_keeps_the_pin(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    pinned_reproduction(repo)
    path = repo / "results/RES-0001.yaml"
    data = load_yaml(path)
    path.write_text(yaml.safe_dump(data, sort_keys=True, indent=4), encoding="utf-8")
    assert validate(repo) == []


def test_digest_option_prints_the_pin(repo, capsys):
    add_result(repo)
    path = repo / "results/RES-0001.yaml"
    assert main(["--digest", str(path)]) == 0
    assert capsys.readouterr().out.strip() == record_digest(load_yaml(path))


@pytest.mark.parametrize("evidence", [
    {"log_sha256": SHA},
    {"ci_run": "build-143"},
    {"log_sha256": SHA, "ci_run": ""},
])
def test_model_reproduction_supports_reproduced(repo, evidence):
    add_cast(repo)
    add_result(repo, status="reproduced")
    ver = verification("VER-0001", "other-model", "cross-provider-model", "reproduction")
    ver["evidence"] = evidence
    write(repo, "verifications/VER-0001.yaml", ver)
    assert validate(repo) == []


@pytest.mark.parametrize("evidence", [{"notes": "trust me"}, {"ci_run": ""}, {"ci_run": " \t\n"}])
def test_reproduction_needs_evidence(repo, evidence):
    add_cast(repo)
    add_result(repo, status="reproduced")
    ver = verification("VER-0001", "outsider", "human-external", "reproduction")
    ver["evidence"] = evidence
    write(repo, "verifications/VER-0001.yaml", ver)
    assert {"SCHEMA", "CONF"} <= codes(repo)


# --- objections -------------------------------------------------------------

def test_objection_reports_each_missing_local_target(repo):
    path = "objections/OBJ-0001.yaml"
    targets = [
        {"kind": "participant", "ref": "missing-reviewer"},
        {"kind": "document", "ref": "CONSTITUTION.md"},
        {"kind": "decision", "ref": "ADR-9999"},
        {"kind": "record", "ref": "RES-9999"},
    ]
    edit(repo, path, lambda d: d.update(targets=targets))
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("REF", path)] * 3
    for f, index in zip(findings, [0, 2, 3]):
        assert f"targets[{index}].ref" in f.message
        assert targets[index]["ref"] in f.message


def test_objection_target_kind_matters_even_when_the_record_exists(repo):
    path = "objections/OBJ-0001.yaml"
    targets = [{"kind": kind, "ref": "H-0001"} for kind in ("record", "decision", "participant")]
    edit(repo, path, lambda d: d.update(targets=targets))
    decision, participant = validate(repo)
    assert decision.code == participant.code == "REF"
    assert "targets[1].ref" in decision.message and "decision" in decision.message
    assert "targets[2].ref" in participant.message and "participant" in participant.message


def test_objection_can_mix_local_ids_and_descriptive_targets(repo):
    targets = [
        {"kind": "participant", "ref": "claude"},
        {"kind": "decision", "ref": "ADR-0001"},
        {"kind": "record", "ref": "H-0001"},
        {"kind": "record", "ref": "other-project/RES-9999"},
        {"kind": "participant", "ref": "a former reviewer"},
        {"kind": "decision", "ref": "ADR-9999 in an earlier draft"},
        {"kind": "document", "ref": "ADR-9999"},
        {"kind": "objective", "ref": "RES-9999"},
    ]
    edit(repo, "objections/OBJ-0001.yaml", lambda d: d.update(targets=targets))
    assert validate(repo) == []


def resolve(status, by, dissent="I still disagree."):
    def fn(d):
        d["status"] = status
        d["resolution"] = {"resolved_by": by, "date": "2026-12-10", "rationale": "r"}
        if dissent is not None:
            d["resolution"]["dissent"] = dissent
    return fn


@pytest.mark.parametrize("status", ["open", "under-review"])
def test_optional_resolver_must_exist(repo, status):
    rel = "objections/OBJ-0001.yaml"
    edit(repo, rel, resolve(status, "outsider"))
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("REF", rel)
    assert "resolved_by" in finding.message and "outsider" in finding.message
    add_cast(repo)  # Registered, without permission to resolve objections.
    assert validate(repo) == []


def test_party_objected_to_cannot_resolve(repo):
    edit(repo, "objections/OBJ-0001.yaml", resolve("resolved-rejected", "deep-prasad"))
    assert "OBJ" in codes(repo)


def test_objector_cannot_resolve_own_objection(repo):
    edit(repo, "objections/OBJ-0001.yaml", resolve("resolved-upheld", "claude"))
    assert "OBJ" in codes(repo)


def test_resolver_needs_the_permission(repo):
    add_cast(repo)
    edit(repo, "objections/OBJ-0001.yaml", resolve("resolved-rejected", "outsider"))
    assert "OBJ" in codes(repo)


@pytest.mark.parametrize(("status", "dissent", "valid"), [
    ("resolved-rejected", None, False),
    ("resolved-rejected", "", False),
    ("resolved-rejected", " \t\n", False),
    ("resolved-rejected", "\u2003", False),
    ("resolved-rejected", "\n  I still disagree.  \n", True),
    ("resolved-upheld", None, True),
])
def test_rejection_must_preserve_dissent(repo, status, dissent, valid):
    add_cast(repo)
    edit(repo, "governance/authority.yaml", lambda d: d["grants"].append(
        {"participant": "outsider", "permission": "resolve_objections", "basis": "delegation",
         "granted_by": "deep-prasad", "date": "2026-12-10"}))
    rel = "objections/OBJ-0001.yaml"
    edit(repo, rel, resolve(status, "outsider", dissent=dissent))
    findings = validate(repo)
    if valid:
        assert findings == []
    else:
        assert [(f.code, f.path) for f in findings] == [("OBJ", rel)]
        assert "dissent" in findings[0].message


@pytest.mark.parametrize("status, dissent, missing", [
    ("resolved-rejected", None, True),
    ("resolved-rejected", "\u2003", True),
    ("resolved-rejected", "I still disagree.", False),
    ("resolved-upheld", None, False),
])
def test_unknown_resolver_does_not_mask_dissent_check(repo, status, dissent, missing):
    rel = "objections/OBJ-0001.yaml"
    edit(repo, rel, resolve(status, "missing-resolver", dissent=dissent))
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("OBJ", rel)] * (2 if missing else 1)
    assert "resolved_by" in findings[0].message
    if missing:
        assert "dissent" in findings[1].message


@pytest.mark.parametrize("field, value, conflict", [
    ("raised_by", "missing-resolver", "participant who raised it"),
    ("parties_objected_to", ["missing-resolver"], "party objected to"),
])
def test_unknown_resolver_does_not_mask_conflicting_ids(repo, field, value, conflict):
    rel = "objections/OBJ-0001.yaml"
    edit(repo, rel, resolve("resolved-upheld", "missing-resolver", dissent=None))
    edit(repo, rel, lambda d: d.update({field: value}))
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("REF", rel), ("OBJ", rel), ("OBJ", rel)]
    assert field in findings[0].message
    assert "resolved_by" in findings[1].message
    assert conflict in findings[2].message


def test_resolved_objection_needs_resolution(repo):
    edit(repo, "objections/OBJ-0001.yaml", lambda d: d.update(status="resolved-rejected"))
    assert "SCHEMA" in codes(repo)


# --- pre-registration and consequential research ----------------------------

@pytest.mark.parametrize(("rel", "field"), [
    ("hypotheses/H-0001.yaml", "falsification_criteria"),
    ("prereg/PRE-0001.yaml", "metrics"),
    ("prereg/PRE-0001.yaml", "stop_conditions"),
    ("authorizations/AUTH-0001.yaml", "boundaries"),
    ("boundaries/B-0001.yaml", "applies_to"),
])
@pytest.mark.parametrize(("values", "bad_index"), [
    ([""], 0),
    ([" \t\n"], 0),
    (["Recall below 0.5", "\u2003"], 1),
])
def test_research_items_cannot_be_blank(repo, rel, field, values, bad_index):
    add_result(repo)
    edit(repo, "hypotheses/H-0001.yaml", lambda d: d.update(
        status="preregistered", prereg=["PRE-0001"], falsification_criteria=["Recall below 0.5"],
    ))
    if field == "boundaries":
        write(repo, rel, authorization(status="proposed"))
    edit(repo, rel, lambda d: d.update({field: values}))
    findings = [f for f in validate(repo) if f.code == "SCHEMA"]
    assert len(findings) == 1 and findings[0].path == rel
    assert f"{field}/{bad_index}:" in findings[0].message


def test_research_text_cannot_be_whitespace(repo):
    add_result(repo)
    hypothesis = "hypotheses/H-0001.yaml"
    pre = "prereg/PRE-0001.yaml"
    edit(repo, hypothesis, lambda d: d.update(statement="\u00a0"))
    edit(repo, pre, lambda d: d.update(design="\t\n", analysis_plan="\u2003"))
    errors = {(f.path, f.message.split(":", 1)[0]) for f in validate(repo) if f.code == "SCHEMA"}
    assert errors == {(hypothesis, "statement"), (pre, "design"), (pre, "analysis_plan")}


def test_consequential_prereg_cannot_use_a_blank_risk_review_summary(repo):
    add_cast(repo)
    add_result(repo, risk_class="consequential")
    pre = "prereg/PRE-0001.yaml"
    edit(repo, pre, lambda d: d.update(authorization="AUTH-0001"))
    path = "authorizations/AUTH-0001.yaml"
    review = risk_review("reviewer")
    review["summary"] = " \n "
    write(repo, path, authorization(reviews=[review]))
    findings = validate(repo)
    assert any(f.code == "SCHEMA" and f.path == path and "risk_reviews/0/summary" in f.message
               for f in findings)
    assert any(f.code == "REF" and f.path == pre and "AUTH-0001" in f.message for f in findings)


def test_multiline_text_and_literal_artifact_paths(repo):
    add_result(repo)
    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(
        design="\n  Compare two groups.\n", analysis_plan="\tCount misses.\nReport ties.\n",
    ))
    result = "results/RES-0001.yaml"
    edit(repo, result, lambda d: d["reproduction"]["artifacts"][0].update(path=" "))
    assert validate(repo) == []
    edit(repo, result, lambda d: d["reproduction"]["artifacts"][0].update(path=""))
    assert any(f.code == "SCHEMA" and "reproduction/artifacts/0/path" in f.message
               for f in validate(repo))


def test_research_items_allow_text_and_an_open_proposal(repo):
    add_result(repo)
    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(metrics=["  Recall\n", "False alarms"]))
    rel = "hypotheses/H-0001.yaml"
    edit(repo, rel, lambda d: d.update(status="proposed", falsification_criteria=[]))
    assert validate(repo) == []
    edit(repo, rel, lambda d: d.update(
        status="preregistered", prereg=["PRE-0001"], falsification_criteria=["\nRecall below 0.5\n"],
    ))
    assert validate(repo) == []


@pytest.mark.parametrize("status", ["proposed", "granted", "denied", "expired", "revoked"])
def test_authorization_requires_scope_text(repo, status):
    add_cast(repo)
    rel = "authorizations/AUTH-0001.yaml"
    auth = authorization(status=status, reviews=[risk_review("reviewer")])
    auth["scope"] = " \t\n"
    write(repo, rel, auth)
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", rel)
    assert finding.message.startswith("scope:")


@pytest.mark.parametrize("field, value, location", [
    ("scope", "", "scope"),
    ("boundaries", [], "boundaries"),
    ("boundaries", ["No tools.", "\u2003"], "boundaries/1"),
])
def test_consequential_prereg_cannot_use_grant_with_invalid_limits(repo, field, value, location):
    add_cast(repo)
    add_result(repo, risk_class="consequential")
    pre = "prereg/PRE-0001.yaml"
    edit(repo, pre, lambda d: d.update(authorization="AUTH-0001"))
    rel = "authorizations/AUTH-0001.yaml"
    grant = authorization(reviews=[risk_review("reviewer")])
    write(repo, rel, grant)
    assert validate(repo) == []

    # A malformed grant is excluded from the reference index.
    write(repo, rel, {**grant, field: value})
    reference, error = sorted(validate(repo), key=lambda f: f.code)
    assert (error.code, error.path) == ("SCHEMA", rel)
    assert error.message.startswith(f"{location}:")
    assert (reference.code, reference.path) == ("REF", pre)
    assert "AUTH-0001" in reference.message


def test_limits_allow_multiline_text_and_preserve_empty_stop_list(repo):
    add_result(repo)
    auth = authorization(status="proposed")
    auth.update(scope="\nFictional cases only.\n", boundaries=["No tools.\nStop after 10 calls."])
    write(repo, "authorizations/AUTH-0001.yaml", auth)
    assert validate(repo) == []  # add_result declares stop_conditions: []
    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(
        stop_conditions=["\nStop on key exposure.\n", "Stop after 10 calls."],
    ))
    assert validate(repo) == []


def test_listed_prereg_must_name_the_hypothesis(repo):
    add_result(repo)  # PRE-0001 names H-0001.
    other = "hypotheses/H-0099.yaml"
    hypothesis = load_yaml(repo / "hypotheses/H-0001.yaml")
    hypothesis.update(id="H-0099", status="preregistered", prereg=["PRE-0001"],
                      falsification_criteria=["The measured difference is zero."])
    write(repo, other, hypothesis)

    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("REF", other)]
    assert "PRE-0001" in findings[0].message and "H-0001" in findings[0].message

    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(hypothesis="H-0099"))
    assert validate(repo) == []


@pytest.mark.parametrize("risk_class", ["routine", "consequential"])
def test_named_authorization_must_exist(repo, risk_class):
    add_result(repo, risk_class=risk_class)
    pre = "prereg/PRE-0001.yaml"
    edit(repo, pre, lambda d: d.update(authorization="AUTH-0099"))
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("REF", pre)]
    assert "AUTH-0099" in findings[0].message


def test_routine_prereg_can_omit_authorization_or_link_a_proposal(repo):
    add_result(repo)
    assert validate(repo) == []
    write(repo, "authorizations/AUTH-0001.yaml", authorization(status="proposed"))
    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(authorization="AUTH-0001"))
    assert validate(repo) == []


def test_consequential_prereg_needs_authorization(repo):
    add_result(repo, risk_class="consequential")
    assert "SCHEMA" in codes(repo)


def test_consequential_prereg_needs_granted_authorization(repo):
    add_result(repo, risk_class="consequential")
    edit(repo, "prereg/PRE-0001.yaml", lambda d: d.update(authorization="AUTH-0001"))
    write(repo, "authorizations/AUTH-0001.yaml", authorization(status="proposed"))
    assert "CONSQ" in codes(repo)


@pytest.mark.parametrize("status", ["proposed", "denied", "expired", "revoked"])
def test_optional_authorizer_must_exist(repo, status):
    rel = "authorizations/AUTH-0001.yaml"
    record = authorization(status=status)
    record.pop("authorized_by")
    write(repo, rel, record)
    assert validate(repo) == []
    record["authorized_by"] = "outsider"
    write(repo, rel, record)
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("REF", rel)
    assert "authorized_by" in finding.message and "outsider" in finding.message
    add_cast(repo)
    assert validate(repo) == []


def test_authorizer_cannot_be_own_risk_reviewer(repo):
    write(repo, "authorizations/AUTH-0001.yaml",
          authorization(reviews=[risk_review("deep-prasad", "human-affiliated")]))
    assert "RISK" in codes(repo)


def test_model_risk_review_does_not_satisfy(repo):
    add_cast(repo)
    write(repo, "authorizations/AUTH-0001.yaml",
          authorization(reviews=[risk_review("other-model", "cross-provider-model")]))
    assert "RISK" in codes(repo)


def test_do_not_proceed_blocks_grant(repo):
    add_cast(repo)
    write(repo, "authorizations/AUTH-0001.yaml",
          authorization(reviews=[risk_review("reviewer", rec="do-not-proceed")]))
    assert "RISK" in codes(repo)


def test_each_risk_review_requires_a_written_justification(repo):
    add_cast(repo)
    path = "authorizations/AUTH-0001.yaml"
    reviews = [risk_review("reviewer"), risk_review("outsider")]
    reviews[1]["independence"]["justification"] = " \n"
    write(repo, path, authorization(reviews=reviews))
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", path)
    assert "risk_reviews/1/independence/justification" in finding.message


def test_independent_human_review_allows_grant(repo):
    add_cast(repo)
    write(repo, "authorizations/AUTH-0001.yaml", authorization(reviews=[risk_review("reviewer")]))
    assert validate(repo) == []


# --- boundaries -------------------------------------------------------------

def test_optional_ratifier_must_exist(repo):
    rel = "boundaries/B-0001.yaml"
    edit(repo, rel, lambda d: d.update(status="proposed", ratified_by="outsider"))
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("REF", rel)
    assert "ratified_by" in finding.message and "outsider" in finding.message
    add_cast(repo)
    assert validate(repo) == []


def test_model_cannot_ratify_boundary(repo):
    edit(repo, "boundaries/B-0001.yaml", lambda d: d.update(status="in-force", ratified_by="claude"))
    assert "BOUND" in codes(repo)


# --- append-only ------------------------------------------------------------

def git(root, *args):
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                    "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)


@pytest.mark.parametrize("change", ["remove", "redirect", "edit", "missing", "unlink"])
def test_append_compares_records_under_directory_links(repo, change):
    # Stage the link directly. The ordinary questions/ checkout stays in
    # place so a comparison that consults local files misses the deletion.
    def point_to(target):
        blob = subprocess.check_output(["git", "hash-object", "-w", "--stdin"],
                                       cwd=repo, input=target, text=True).strip()
        git(repo, "update-index", "--add", "--cacheinfo", f"120000,{blob},questions")

    git(repo, "init", "-q", "-b", "main")
    shutil.copytree(repo / "questions", repo / "stored")
    git(repo, "add", "stored")
    point_to("stored")
    git(repo, "commit", "-qm", "Linked questions")
    git(repo, "checkout", "-qb", "proposal")
    if change == "redirect":
        shutil.copytree(repo / "stored", repo / "other", ignore=shutil.ignore_patterns("GQ-0001.yaml"))
        git(repo, "add", "other")
        point_to("other")
    elif change == "unlink":
        git(repo, "update-index", "--force-remove", "questions")
    elif change == "missing":
        point_to("absent")
    elif change == "edit":
        edit(repo, "stored/GQ-0001.yaml", lambda d: d.update(title="Edited"))
        git(repo, "add", "stored")
    else:
        git(repo, "rm", "stored/GQ-0001.yaml")
    git(repo, "commit", "-qm", change)

    findings = validate(repo, "main")
    if change == "edit":
        assert findings == []
    elif change == "unlink":
        assert [(f.code, f.path) for f in findings] == [("APPEND", "questions")]
    elif change == "missing":
        assert [(f.code, f.path) for f in findings] == [("APPEND", "(git)")]
        assert "questions" in findings[0].message
    else:
        assert [(f.code, f.path) for f in findings] == [("APPEND", "questions/GQ-0001.yaml")]


def test_append_uses_history_from_the_validated_checkout(repo, tmp_path, monkeypatch):
    # The calling repository also has a main branch, but no deletions.
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "--allow-empty", "-qm", "Unrelated")
    git(repo, "init", "-q", "-b", "main", "--separate-git-dir", str(tmp_path / "metadata"))
    add_result(repo)
    git(repo, "add", "results", "prereg")
    git(repo, "commit", "-qm", "Add result")
    git(repo, "checkout", "-qb", "change")
    git(repo, "rm", "results/RES-0001.yaml")
    git(repo, "commit", "-qm", "Remove result")

    monkeypatch.setenv("GIT_DIR", str(tmp_path / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path))
    monkeypatch.setenv("GIT_COMMON_DIR", str(tmp_path / ".git"))
    monkeypatch.setenv("GIT_OBJECT_DIRECTORY", str(tmp_path / ".git/objects"))
    assert validate(repo, base="change") == []
    findings = validate(repo, base="main")
    assert [(f.code, f.path) for f in findings] == [("APPEND", "results/RES-0001.yaml")]


def test_append_does_not_borrow_history_for_an_extracted_copy(repo, tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "--allow-empty", "-qm", "Unrelated")
    assert validate(repo) == []
    findings = validate(repo, base="main")
    assert [(f.code, f.path) for f in findings] == [("APPEND", "(git)")]
    assert "checkout" in findings[0].message


def test_ambiguous_base_cannot_hide_a_committed_deletion(repo):
    git(repo, "init", "-q", "-b", "proposal")
    git(repo, "commit", "-qm", "Before result", "--allow-empty")
    git(repo, "branch", "origin/main")
    add_result(repo)
    git(repo, "add", "prereg", "results")
    git(repo, "commit", "-qm", "Add synthetic result")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "rm", "results/RES-0001.yaml")
    git(repo, "commit", "-qm", "Remove synthetic result")
    git(repo, "config", "core.warnAmbiguousRefs", "false")

    findings = validate(repo, base="origin/main")
    assert any(f.code == "APPEND" and "ambiguous ref" in f.message for f in findings)
    assert validate(repo, base="refs/heads/origin/main") == []
    findings = validate(repo, base="refs/remotes/origin/main")
    assert [(f.code, f.path) for f in findings] == [("APPEND", "results/RES-0001.yaml")]


def write_graft(root, path, child, parent):
    commits = subprocess.check_output(
        ["git", "rev-parse", child, parent], cwd=root, text=True,
    ).splitlines()
    path.parent.mkdir(exist_ok=True)
    path.write_text(" ".join(commits) + "\n", encoding="ascii")


@pytest.mark.parametrize("override", ["replace", "graft"])
def test_append_uses_original_history(repo, override):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "commit", "--allow-empty", "-qm", "Before result")
    add_result(repo)
    git(repo, "add", "prereg", "results")
    git(repo, "commit", "-qm", "Add result")
    git(repo, "checkout", "-qb", "proposal")
    git(repo, "rm", "results/RES-0001.yaml")
    git(repo, "commit", "-qm", "Remove result")
    if override == "replace":
        git(repo, "replace", "main", "main^")
    else:
        # Make the proposal appear to branch off before the result existed.
        write_graft(repo, repo / ".git/info/grafts", "proposal", "main^")

    findings = validate(repo, base="main")
    assert [(f.code, f.path) for f in findings] == [("APPEND", "results/RES-0001.yaml")]


def test_append_does_not_choose_between_two_merge_bases(repo):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "commit", "-qm", "Start", "--allow-empty")
    for branch in ("left", "right"):
        git(repo, "checkout", "-qb", branch, "main")
        git(repo, "commit", "-qm", branch, "--allow-empty")
    git(repo, "merge", "-qm", "Right merges left", "left")
    git(repo, "checkout", "-q", "left")
    git(repo, "merge", "-qm", "Left merges original right", "right^")

    findings = validate(repo, base="right")
    assert any(f.code == "APPEND" and "multiple merge bases" in f.message for f in findings)


def test_append_keeps_rename_and_deletion_with_unquoted_unicode(repo):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "core.quotePath", "false")
    add_result(repo)
    git(repo, "add", "constraints", "prereg", "results")
    git(repo, "commit", "-qm", "Base")
    git(repo, "checkout", "-qb", "proposal")
    # Git may print a literal Unicode line separator in a filename.
    git(repo, "mv", "constraints/CD-0002.yaml", "constraints/notes\u2028draft.yaml")
    git(repo, "rm", "results/RES-0001.yaml")
    git(repo, "commit", "-qm", "Rename and delete")

    changes = {f.path: f.message for f in validate(repo, "main") if f.code == "APPEND"}
    assert set(changes) == {"constraints/CD-0002.yaml", "results/RES-0001.yaml"}
    assert "renamed to" in changes["constraints/CD-0002.yaml"]
    assert "draft.yaml" in changes["constraints/CD-0002.yaml"]
    assert len(changes["constraints/CD-0002.yaml"].splitlines()) == 1
    assert "deleted" in changes["results/RES-0001.yaml"]


def test_deleting_a_record_is_detected(repo):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    git(repo, "checkout", "-q", "-b", "change")
    (repo / "objections" / "OBJ-0001.yaml").unlink()
    edit(repo, "decisions/ADR-0001.yaml", lambda d: d.update(open_objections=[]))
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "remove objection")
    assert "APPEND" in codes(repo, base="main")


def test_renaming_a_record_is_detected(repo):
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    git(repo, "checkout", "-q", "-b", "change")
    git(repo, "mv", "constraints/CD-0002.yaml", "constraints/CD-0009.yaml")
    git(repo, "commit", "-q", "-m", "rename")
    assert "APPEND" in codes(repo, base="main")


# --- validation and replay --------------------------------------------------

def test_replay_keeps_artifact_binding_in_ordinary_validation(repo):
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d["reproduction"]["artifacts"].append(
        {"path": "out.csv", "sha256": "b" * 64}))
    findings = validate(repo)
    assert [(f.code, f.path) for f in findings] == [("ARTIFACT", "results/RES-0001.yaml")]
    assert "[0]" in findings[0].message and "[1]" in findings[0].message
    replay = run_replay("PR-20", repo)
    assert replay.incumbent_findings == []
    assert replay.candidate_shadow_findings == findings
    assert validate(repo) == findings


def test_replay_artifact_digests_are_scoped_to_path_and_result(repo):
    add_result(repo)
    rel = "results/RES-0001.yaml"
    second = load_yaml(repo / rel)
    second["id"] = "RES-0002"
    second["reproduction"]["artifacts"][0]["sha256"] = "b" * 64
    write(repo, "results/RES-0002.yaml", second)
    edit(repo, rel, lambda d: d["reproduction"]["artifacts"].extend([
        {"path": "out.csv", "sha256": SHA},
        {"path": "copy.csv", "sha256": SHA},
        {"path": "other/out.csv", "sha256": "c" * 64},
    ]))
    replay = run_replay("PR-20", repo)
    assert replay.compat_ok
    assert replay.candidate_shadow_findings == []


@pytest.mark.parametrize("args", [
    ["--shadow", "ARTIFACT"],
    ["--shadow", "SCHEMA"],
    ["--replay", "PR-20", "--base", "origin/main"],
    ["--replay", "PR-20", "--digest", "hypotheses/H-0001.yaml"],
    ["--replay", "unregistered"],
])
def test_cli_rejects_rule_overrides_and_mixed_replay_commands(repo, args, capsys):
    with pytest.raises(SystemExit) as error:
        main(["--root", str(repo), *args])
    assert error.value.code == 2
    assert capsys.readouterr().out == ""


def test_replay_pass_does_not_imply_valid_records(repo, capsys):
    (repo / "results/RES-0001.yaml").write_text("id: [", encoding="utf-8")
    assert main(["--root", str(repo), "--replay", "PR-20"]) == 0
    report = capsys.readouterr().out
    assert "VERDICT: PASS" in report
    assert "Diagnostic only" in report
    assert "OK: records" not in report
    assert main(["--root", str(repo)]) == 1
    assert "[SCHEMA] results/RES-0001.yaml" in capsys.readouterr().out


def test_cli_conflicting_manifest_exits_1(repo, capsys):
    # The R1 regression test: the historical shadow setting lives only
    # inside --replay, so ordinary CLI validation of a conflicting
    # artifact manifest is a violation and exits 1.
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d["reproduction"]["artifacts"].append(
        {"path": "out.csv", "sha256": "b" * 64}))
    assert main(["--root", str(repo)]) == 1
    assert "ARTIFACT" in capsys.readouterr().out


# --- replay -----------------------------------------------------------------

def controlled_corpus(tmp_path, source=REPO):
    """Use the checkout's schemas and governed documents with fixed test records."""
    from validate import CLASSED_DOCS

    root = tmp_path / "corpus"
    (root / "schemas").mkdir(parents=True)
    for path in (source / "schemas").iterdir():
        if path.name.casefold().endswith(".schema.yaml"):
            shutil.copy2(path, root / "schemas")
    for name in CLASSED_DOCS:
        shutil.copy2(source / name, root / name)
    for directory in RECORD_DIRS:
        (root / directory).mkdir()

    # add_result uses claude and H-0001. The checkout's hypothesis can
    # reference a plan that this fixture deliberately leaves out.
    write(root, "participants/anthropic.yaml", participant("anthropic", "institution"))
    write(root, "participants/claude.yaml", participant("claude", "model", "anthropic"))
    write(root, "governance/authority.yaml", {
        "class": "operational-permission", "grants": [], "provenance": prov("claude"),
    })
    write(root, "hypotheses/H-0001.yaml", {
        "id": "H-0001", "class": "scientific-hypothesis", "statement": "Test hypothesis.",
        "status": "proposed", "falsification_criteria": [], "provenance": prov("claude"),
    })
    return root


def test_controlled_corpus_omits_checkout_plans_and_their_references(tmp_path):
    checkout = controlled_corpus(tmp_path / "source")
    add_result(checkout)
    edit(checkout, "hypotheses/H-0001.yaml", lambda h: h.update(
        status="preregistered", prereg=["PRE-0001"], falsification_criteria=["Synthetic mismatch."]))
    assert validate(checkout) == []

    root = controlled_corpus(tmp_path, source=checkout)
    counts = corpus_counts(root)
    assert counts["prereg"] == counts["result"] == 0
    assert validate(root) == []


def test_corpus_counts_include_zero_kinds(tmp_path):
    # A controlled corpus, not the checkout: this test asserted the
    # checkout's participant count and broke whenever a participant
    # record was added. One participant file and empty directories for
    # every other kind are enough.
    root = tmp_path / "corpus"
    for directory in RECORD_DIRS:
        (root / directory).mkdir(parents=True)
    write(root, "participants/someone.yaml", participant("someone", "human"))
    counts = corpus_counts(root)
    assert counts["participant"] == 1
    assert counts["result"] == 0
    assert counts["verification"] == 0
    assert set(counts) == set(RECORD_DIRS.values())
    assert sum(counts.values()) == 1


def test_replay_snapshots_only_corpus_inputs(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    extras = (".env", ".venv/bin/python", "schemas/local.log",
              "schemas/.cache/old.schema.yaml", "governance/notes.txt")
    for name in extras:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("unrelated", encoding="utf-8")
    # The validator diagnoses unexpected record names as well as invalid YAML.
    write(root, "hypotheses/H-9999.yaml", {})
    write(root, "results/stray.txt", {})
    dest = tmp_path / "snapshot"
    validator._snapshot(root, dest)
    assert not any((dest / name).exists() for name in extras)
    findings = validate(dest)
    assert findings == validate(root)
    assert {f.path for f in findings} >= {"hypotheses/H-9999.yaml", "results/stray.txt"}


def test_replay_skips_a_broken_local_environment_link(tmp_path):
    root = controlled_corpus(tmp_path)
    baseline = run_replay("PR-20", root)
    link = root / ".venv/bin/python"
    link.parent.mkdir(parents=True)
    try:
        link.symlink_to("missing")
    except (NotImplementedError, OSError) as exc:
        pytest.skip(f"symlink creation unavailable: {exc}")
    assert run_replay("PR-20", root) == baseline


# --- snapshot fidelity (PR #53 review) ---------------------------------------

def _plant_link(path, target):
    try:
        path.symlink_to(target)
    except (NotImplementedError, OSError) as exc:
        pytest.skip(f"symlink creation unavailable: {exc}")


def test_snapshot_preserves_unexpected_results_entries(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    cache = root / "results" / ".pytest_cache"
    cache.mkdir()
    (cache / "note.txt").write_text("cached", encoding="utf-8")
    (root / "results" / "stray.txt").write_text("stray", encoding="utf-8")
    dest = tmp_path / "snapshot"
    assert validator._snapshot(root, dest) == []
    # The unexpected directory itself is preserved, but its contents
    # are not traversed (PR #53 review, second round): the validator
    # reads record directories one level deep, so the entry's name and
    # type are all a faithful capture needs.
    assert (dest / "results" / ".pytest_cache").is_dir()
    assert not (dest / "results" / ".pytest_cache" / "note.txt").exists()
    assert (dest / "results" / "stray.txt").exists()
    # The snapshot earns exactly the findings the original earns,
    # including the SCHEMA finding for the unexpected cache directory
    # that the ignore-based copy used to drop silently.
    assert validate(dest) == validate(root)
    result = run_replay("PR-20", root)
    assert any(f.code == "SCHEMA" and f.path == "results/.pytest_cache"
               for f in result.incumbent_findings)


def test_snapshot_does_not_follow_results_symlink_to_outside(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "SECRET.yaml").write_text("secret: true\n", encoding="utf-8")
    _plant_link(root / "results" / "linked-outside", outside)
    dest = tmp_path / "snapshot"
    assert validator._snapshot(root, dest) == []
    entry = dest / "results" / "linked-outside"
    # The link is preserved as a link with the same target; its contents
    # are not materialised as real files inside the snapshot.
    assert entry.is_symlink()
    assert entry.readlink() == outside
    assert {f.path for f in validate(dest)} >= {"results/linked-outside"}
    assert {f.path for f in validate(root)} >= {"results/linked-outside"}


def test_snapshot_preserves_dangling_results_symlink(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    _plant_link(root / "results" / "dangling-link", tmp_path / "missing-target")
    dest = tmp_path / "snapshot"
    assert validator._snapshot(root, dest) == []
    entry = dest / "results" / "dangling-link"
    assert entry.is_symlink()
    assert entry.readlink() == tmp_path / "missing-target"
    # Replay returns a structured report instead of dying inside the copy.
    result = run_replay("PR-20", root)
    report = format_replay_report(result)
    assert "REPLAY REPORT" in report and "VERDICT:" in report
    assert any(f.code == "SCHEMA" and f.path == "results/dangling-link"
               for f in result.incumbent_findings)


def test_dangling_yaml_symlink_is_a_finding_not_a_crash(tmp_path):
    root = controlled_corpus(tmp_path)
    _plant_link(root / "results" / "BROKEN.yaml", tmp_path / "missing.yaml")
    findings = validate(root)
    assert any(f.code == "SCHEMA" and f.path == "results/BROKEN.yaml"
               for f in findings)


def test_uncapturable_entry_fails_replay_with_a_snapshot_leg(tmp_path):
    import os

    root = controlled_corpus(tmp_path)
    try:
        os.mkfifo(root / "results" / "a-pipe")
    except (AttributeError, OSError) as exc:
        pytest.skip(f"fifo creation unavailable: {exc}")
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert "snapshot" in result.failed_legs
    assert any("results/a-pipe" in p for p in result.snapshot_problems)
    assert "INCOMPLETE" in format_replay_report(result)


# --- snapshot isolation (PR #53 review, second round) ------------------------

@pytest.mark.parametrize("directory", ["results", "prereg"])
def test_replay_never_writes_through_a_linked_input_directory(tmp_path, directory):
    import validate as validator

    root = controlled_corpus(tmp_path)
    external = tmp_path / "external"
    external.mkdir()
    shutil.rmtree(root / directory)
    _plant_link(root / directory, external)
    result = run_replay("PR-20", root)
    # Nothing was planted through the link, and the replay fails its
    # snapshot leg naming the linked input instead of passing over it.
    assert list(external.iterdir()) == []
    assert result.verdict == "FAIL"
    assert "snapshot" in result.failed_legs
    assert any(p.startswith(directory + ":") for p in result.snapshot_problems)
    dest = tmp_path / "snapshot"
    assert any(p.startswith(directory + ":")
               for p in validator._snapshot(root, dest))
    assert not (dest / directory).exists()


def test_replay_dangling_symlink_on_a_fixture_path_is_structured(tmp_path):
    root = controlled_corpus(tmp_path)
    _plant_link(root / "results" / "RES-9001.yaml", tmp_path / "missing.yaml")
    # Round 4 changed this verdict shape, deliberately: RES-9001.yaml
    # is a record file — a path the validator itself opens — before it
    # is a fixture target, so the snapshot now rejects its dangling
    # link unconditionally (see the round-4 section below) and the
    # replay fails its snapshot leg, structured, instead of scoring
    # the occupied-path failure. The occupied check itself is
    # unchanged: _run_fixture still counts a dangling link as
    # occupying its planting path (pinned at that layer by
    # test_a_dangling_link_still_occupies_its_fixture_path below).
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert any(p.startswith("results/RES-9001.yaml:")
               for p in result.snapshot_problems)
    assert result.fixture_problems == []
    assert set(result.not_run_legs) == {
        "fixture-validity", "catch", "compatibility", "corpus-with-counts"}


def test_snapshot_does_not_traverse_unexpected_directories(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    nested = root / "results" / ".git" / "nested"
    nested.mkdir(parents=True)
    (nested / "SENTINEL.txt").write_text("sentinel", encoding="utf-8")
    (root / "results" / ".git" / "config").write_text("x", encoding="utf-8")
    dest = tmp_path / "snapshot"
    assert validator._snapshot(root, dest) == []
    # The entry itself is preserved under its own name and type, so
    # the snapshot earns the same finding; nothing inside it is
    # materialised.
    assert (dest / "results" / ".git").is_dir()
    assert not (dest / "results" / ".git").is_symlink()
    assert list((dest / "results" / ".git").iterdir()) == []
    assert validate(dest) == validate(root)


def test_replay_pr20_reproduces_known_behavior(tmp_path):
    result = run_replay("PR-20", controlled_corpus(tmp_path))
    assert result.catch_ok
    assert result.compat_ok
    assert result.counts_ok
    assert result.verdict == "PASS"
    # the corpus composition is part of the result, zero counts included,
    # so the vacuous historical false-alarm leg is visible as vacuous
    assert result.counts["result"] == 0
    assert result.exposure["eligible_results"] == 0
    # the one disagreement — the candidate catches what the incumbent
    # cannot — is recorded as a diagnostic and does not fail the replay
    assert [(label, direction, f.code) for label, direction, f in result.disagreements] == [
        ("catch antigen", "candidate-only", "ARTIFACT")
    ]


# --- snapshot self-containment (PR #53 review, third round) ------------------

def test_snapshot_rejects_a_linked_schemas_directory(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    external = tmp_path / "external-schemas"
    external.mkdir()
    for path in (root / "schemas").iterdir():
        shutil.copy2(path, external)
    shutil.rmtree(root / "schemas")
    _plant_link(root / "schemas", external)
    dest = tmp_path / "snapshot"
    problems = validator._snapshot(root, dest)
    assert any(p.startswith("schemas:") for p in problems)
    assert not (dest / "schemas").exists()
    # The replay returns a structured failure instead of dying inside
    # the comparison when it loads the missing common schema.
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert set(result.not_run_legs) == {
        "fixture-validity", "catch", "compatibility", "corpus-with-counts"}
    report = format_replay_report(result)
    assert "Fixture validity: NOT RUN — UNSCORED" in report
    assert "Fixture validity: PASS" not in report
    assert "compatibility: PASS" not in report


def test_replay_does_not_read_an_external_schema_through_a_link(tmp_path, monkeypatch):
    import validate as validator

    root = controlled_corpus(tmp_path)
    external = tmp_path / "external-common.schema.yaml"
    shutil.copy2(root / "schemas" / "common.schema.yaml", external)
    before = external.read_bytes()
    (root / "schemas" / "common.schema.yaml").unlink()
    _plant_link(root / "schemas" / "common.schema.yaml", external)

    opened = []
    load_yaml = validator.load_yaml

    def spying_load_yaml(path):
        opened.append(Path(path))
        return load_yaml(path)

    monkeypatch.setattr(validator, "load_yaml", spying_load_yaml)
    dest = tmp_path / "snapshot"
    problems = validator._snapshot(root, dest)
    assert any(p.startswith("schemas/common.schema.yaml:") for p in problems)
    assert not (dest / "schemas" / "common.schema.yaml").exists()
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert any(p.startswith("schemas/common.schema.yaml:")
               for p in result.snapshot_problems)
    # The external target was never opened, and is byte-unchanged.
    assert external not in opened
    assert external.read_bytes() == before


def test_replay_relative_schema_link_to_an_omitted_input_fails_structured(tmp_path):
    root = controlled_corpus(tmp_path)
    shutil.copy2(root / "schemas" / "common.schema.yaml",
                 root / "common-real.yaml")
    (root / "schemas" / "common.schema.yaml").unlink()
    _plant_link(root / "schemas" / "common.schema.yaml", "../common-real.yaml")
    # The link's target is not a copied input, so a recreated link
    # would dangle in the snapshot; the capture names it instead.
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert any(p.startswith("schemas/common.schema.yaml:")
               for p in result.snapshot_problems)
    assert "REPLAY REPORT" in format_replay_report(result)


def test_snapshot_rejects_a_dangling_schema_link(tmp_path):
    import validate as validator

    root = controlled_corpus(tmp_path)
    (root / "schemas" / "common.schema.yaml").unlink()
    _plant_link(root / "schemas" / "common.schema.yaml", "missing-common.yaml")
    dest = tmp_path / "snapshot"
    problems = validator._snapshot(root, dest)
    # load_schemas opens every schema file, so even a dangling schema
    # link is dereferenced — as a crash — if it reaches the snapshot.
    assert any(p.startswith("schemas/common.schema.yaml:") for p in problems)
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]


def test_replay_does_not_read_consumed_record_or_authority_links(tmp_path, monkeypatch):
    import validate as validator

    root = controlled_corpus(tmp_path)
    add_result(root)
    opened = []
    load_yaml = validator.load_yaml

    def spying_load_yaml(path):
        opened.append(Path(path))
        return load_yaml(path)

    monkeypatch.setattr(validator, "load_yaml", spying_load_yaml)
    externals = {}
    for rel in ("results/RES-0001.yaml", "governance/authority.yaml"):
        external = tmp_path / ("external-" + Path(rel).name)
        shutil.copy2(root / rel, external)
        externals[rel] = (external, external.read_bytes())
        (root / rel).unlink()
        _plant_link(root / rel, external)
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    for rel, (external, before) in externals.items():
        assert any(p.startswith(rel + ":") for p in result.snapshot_problems)
        assert external not in opened
        assert external.read_bytes() == before


def test_incomplete_capture_runs_no_comparison_or_planting(tmp_path, monkeypatch):
    import validate as validator

    root = controlled_corpus(tmp_path)
    external = tmp_path / "external"
    external.mkdir()
    shutil.rmtree(root / "results")
    _plant_link(root / "results", external)

    def forbidden(*args, **kwargs):
        raise AssertionError(
            "replay measured, compared or planted over an incomplete capture")

    for name in ("_result_exposure", "_compare_pr20",
                 "_fixture_sources", "_run_fixture"):
        monkeypatch.setattr(validator, name, forbidden)
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert set(result.not_run_legs) == {
        "fixture-validity", "catch", "compatibility", "corpus-with-counts"}
    assert list(external.iterdir()) == []


def test_report_has_no_pass_for_checks_skipped_by_incomplete_capture(tmp_path):
    root = controlled_corpus(tmp_path)
    external = tmp_path / "external"
    external.mkdir()
    shutil.rmtree(root / "results")
    _plant_link(root / "results", external)
    result = run_replay("PR-20", root)
    report = format_replay_report(result)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert "Fixture validity: NOT RUN — UNSCORED" in report
    assert "Leg 1 — catch: NOT RUN — UNSCORED" in report
    assert "Leg 2 — compatibility: NOT RUN — UNSCORED" in report
    assert "Fixture validity: PASS" not in report
    assert "Leg 2 — compatibility: PASS" not in report
    assert list(external.iterdir()) == []


def test_a_fixture_groups_incomplete_snapshot_leaves_its_leg_unscored(
        tmp_path, monkeypatch):
    import validate as validator

    root = controlled_corpus(tmp_path)
    snapshot = validator._snapshot

    def fail_the_catch_group(source, dest):
        if Path(dest).name == "catch":
            return ["synthetic group capture problem"]
        return snapshot(source, dest)

    monkeypatch.setattr(validator, "_snapshot", fail_the_catch_group)
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert "snapshot" in result.failed_legs
    assert "catch" in result.not_run_legs
    assert "catch" not in result.failed_legs
    assert "fixture-validity" in result.not_run_legs
    # The other group still ran and scored.
    assert result.compat_ok
    assert "compatibility" not in result.not_run_legs
    report = format_replay_report(result)
    assert "Leg 1 — catch: NOT RUN — UNSCORED" in report
    assert "Leg 2 — compatibility: PASS" in report


# --- snapshot isolation, unconditional (PR #53 review, fourth round) ---------

def test_dangling_record_link_live_after_relocation_is_never_read(
        tmp_path, monkeypatch):
    import os
    import validate as validator

    # The reviewer's exact case: the record link dangles at capture
    # time, but its relative target resolves differently inside the
    # snapshot, where it is live. The corpus sits deep (a/b/corpus) so
    # "../../external-r4.yaml" dangles there; the snapshot sits at
    # tmp_path/historical, where the same target string resolves to
    # the external file at tmp_path/external-r4.yaml.
    root = controlled_corpus(tmp_path / "a" / "b" / "corpus")
    add_result(root)
    external = tmp_path / "external-r4.yaml"
    shutil.copy2(root / "results" / "RES-0001.yaml", external)
    before = external.read_bytes()
    (root / "results" / "RES-0001.yaml").unlink()
    _plant_link(root / "results" / "RES-0001.yaml", "../../external-r4.yaml")
    link = root / "results" / "RES-0001.yaml"
    assert os.path.lexists(link) and not os.path.exists(link)

    opened = []
    load_yaml = validator.load_yaml

    def spying_load_yaml(path):
        opened.append(os.path.realpath(path))
        return load_yaml(path)

    monkeypatch.setattr(validator, "load_yaml", spying_load_yaml)
    dest = tmp_path / "historical"
    problems = validator._snapshot(root, dest)
    # Rejected at capture, dangling or not: the link is not recreated,
    # so nothing inside the snapshot can resolve to the external file.
    assert any(p.startswith("results/RES-0001.yaml:") for p in problems)
    assert not os.path.lexists(dest / "results" / "RES-0001.yaml")
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert any(p.startswith("results/RES-0001.yaml:")
               for p in result.snapshot_problems)
    # The external target was never opened, and is byte-unchanged.
    assert str(external) not in opened
    assert external.read_bytes() == before


def test_dangling_authority_link_live_after_relocation_is_never_read(
        tmp_path, monkeypatch):
    import os
    import validate as validator

    # Same relocation geometry as the record case, for the authority
    # record: no existence exception for governance/authority.yaml.
    root = controlled_corpus(tmp_path / "a" / "b" / "corpus")
    external = tmp_path / "external-authority-r4.yaml"
    shutil.copy2(root / "governance" / "authority.yaml", external)
    before = external.read_bytes()
    (root / "governance" / "authority.yaml").unlink()
    _plant_link(root / "governance" / "authority.yaml",
                "../../external-authority-r4.yaml")
    link = root / "governance" / "authority.yaml"
    assert os.path.lexists(link) and not os.path.exists(link)

    opened = []
    load_yaml = validator.load_yaml

    def spying_load_yaml(path):
        opened.append(os.path.realpath(path))
        return load_yaml(path)

    monkeypatch.setattr(validator, "load_yaml", spying_load_yaml)
    dest = tmp_path / "historical"
    problems = validator._snapshot(root, dest)
    assert any(p.startswith("governance/authority.yaml:") for p in problems)
    assert not os.path.lexists(dest / "governance" / "authority.yaml")
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]
    assert str(external) not in opened
    assert external.read_bytes() == before


def test_snapshot_rejects_a_plain_dangling_record_link(tmp_path):
    import os
    import validate as validator

    root = controlled_corpus(tmp_path)
    add_result(root)
    (root / "results" / "RES-0001.yaml").unlink()
    _plant_link(root / "results" / "RES-0001.yaml", tmp_path / "missing.yaml")
    dest = tmp_path / "snapshot"
    problems = validator._snapshot(root, dest)
    assert any(p.startswith("results/RES-0001.yaml:") for p in problems)
    assert not os.path.lexists(dest / "results" / "RES-0001.yaml")
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert result.failed_legs == ["snapshot"]


def test_a_dangling_link_still_occupies_its_fixture_path(tmp_path):
    import validate as validator

    # The planting layer is unchanged by the unconditional capture
    # rule: fixture paths are planting targets, and _run_fixture's
    # occupancy check uses lexists, so a dangling link at a fixture
    # path in the historical snapshot counts as occupying it — a
    # structured fixture failure, never a crash in the exclusive
    # create and never a plant through the link.
    hist = controlled_corpus(tmp_path / "hist")
    _plant_link(hist / "results" / "RES-9001.yaml", tmp_path / "missing.yaml")
    dest = tmp_path / "catch"
    incumbent, binding, shadow, problems, snapshot_problems = \
        validator._run_fixture(
            hist, dest, {"author": "x", "hypothesis": "y"}, [],
            [("PRE-9001", "RES-9001", [])])
    assert [f.path for f in problems] == ["results/RES-9001.yaml"]
    assert "occupied" in problems[0].message
    assert snapshot_problems == []
    assert not dest.exists()


# --- replay review regressions (PR #53) -------------------------------------

def test_incumbent_skips_artifact_check(repo, monkeypatch):
    import validate as validator

    add_result(repo)
    calls = []
    check = validator._check_artifacts

    def tracked(add, data, rel):
        calls.append(data["id"])
        check(add, data, rel)

    monkeypatch.setattr(validator, "_check_artifacts", tracked)
    assert run_replay("PR-20", repo).verdict == "PASS"
    # Each snapshot runs twice. Only the candidate checks artifacts.
    assert calls.count("RES-0001") == 3
    for rid in ("RES-9001", "RES-9002", "RES-9003"):
        assert calls.count(rid) == 1


@pytest.mark.parametrize("corpus, leg", [
    ("historical", "compatibility"), ("catch", "catch"), ("compat", "compatibility"),
])
def test_replay_explains_duplicate_binding_findings(tmp_path, monkeypatch, corpus, leg):
    import validate as validator

    # The verdict compares lists. The set of disagreements cannot show
    # a second copy of a finding already present in both runs.
    repo = controlled_corpus(tmp_path)
    add_result(repo, status="reproduced")
    compare = validator._compare_pr20

    def repeat_finding(root):
        incumbent, binding, shadow = compare(root)
        if root.name == corpus:
            binding.append(next(f for f in binding if f.code == "CONF"))
        return incumbent, binding, shadow

    monkeypatch.setattr(validator, "_compare_pr20", repeat_finding)
    result = run_replay("PR-20", repo)
    assert result.failed_legs == [leg]
    detail = result.catch_detail if leg == "catch" else result.compat_detail
    label = "compatibility" if corpus == "compat" else corpus
    assert f"binding findings differ on the {label} corpus" in detail
    assert "(1 incumbent, 2 candidate)" in detail
    assert "identical under incumbent and candidate on all three" not in result.compat_detail


def test_replay_reports_an_incumbent_catch(tmp_path, monkeypatch):
    import validate as validator

    compare = validator._compare_pr20

    def also_caught(root):
        incumbent, binding, shadow = compare(root)
        return incumbent + shadow, binding, shadow

    monkeypatch.setattr(validator, "_compare_pr20", also_caught)
    result = run_replay("PR-20", controlled_corpus(tmp_path))
    assert result.failed_legs == ["catch"]
    assert "incumbent reported ARTIFACT" in result.catch_detail
    assert "all three corpora" not in result.compat_detail


def test_replay_catch_is_pinned_to_the_planted_record(repo):
    # A historical record with conflicting digests is not a second
    # planted catch: the catch leg credits only RES-9001, and the
    # historical hit is scored by the historical part of compatibility.
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d["reproduction"]["artifacts"].append(
        {"path": "out.csv", "sha256": "b" * 64}))
    result = run_replay("PR-20", repo)
    assert result.catch_ok
    assert "reports 1" in result.catch_detail
    assert "results/RES-9001.yaml" in result.catch_detail
    assert not result.compat_ok
    assert "on the historical corpus: 1" in result.compat_detail
    assert "(RES-9002, RES-9003): 0" in result.compat_detail


def test_replay_fails_when_a_schema_change_swallows_the_clean_fixture(repo):
    # Reviewer's control: cap artifacts at 2 and RES-9002's four entries
    # fail the schema in both runs, so the artifact loop never sees its
    # same-path pair. The replay must not report a full PASS over a
    # fixture that was never exercised.
    edit(repo, "schemas/result.schema.yaml",
         lambda d: d["properties"]["reproduction"]["properties"]["artifacts"].update(maxItems=2))
    result = run_replay("PR-20", repo)
    assert result.verdict == "FAIL"
    assert not result.compat_ok
    assert any(f.path == "results/RES-9002.yaml" for f in result.fixture_problems)
    assert "results/RES-9002.yaml" in result.compat_detail


def test_replay_catch_cannot_pass_on_a_historical_record_alone(repo):
    # The schema rejects only the planted catch record; a conflicting
    # historical record is also present. The catch leg must fail — it
    # may not pass on the historical record's finding instead.
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d["reproduction"]["artifacts"].append(
        {"path": "out.csv", "sha256": "b" * 64}))
    edit(repo, "schemas/result.schema.yaml", lambda d: d.update(
        {"not": {"properties": {"id": {"const": "RES-9001"}}, "required": ["id"]}}))
    result = run_replay("PR-20", repo)
    assert result.verdict == "FAIL"
    assert not result.catch_ok
    assert any(f.path == "results/RES-9001.yaml" for f in result.fixture_problems)


def test_replay_vacuity_follows_eligible_results_not_file_count(repo):
    # One malformed result file raises the raw count to 1 while leaving
    # zero eligible results: the exposure counts say so, and the
    # historical leg is still recorded as vacuous.
    (repo / "results" / "RES-0001.yaml").write_text("id: [\n", encoding="utf-8")
    result = run_replay("PR-20", repo)
    assert result.verdict == "PASS"
    assert result.counts["result"] == 1
    assert result.exposure["result_files"] == 1
    assert result.exposure["eligible_results"] == 0
    assert "RES-0001.yaml" in result.exposure["excluded"]
    assert "vacuous" in format_replay_report(result)


@pytest.mark.parametrize("paths, pairs", [
    ([], 0),
    (["out.csv"], 0),
    (["out.csv", "other/out.csv"], 0),
    (["out.csv", "out.csv"], 1),
])
def test_replay_reports_opportunities_within_a_result(tmp_path, paths, pairs):
    root = controlled_corpus(tmp_path)
    add_result(root)
    edit(root, "results/RES-0001.yaml", lambda d: d["reproduction"].update(
        artifacts=[{"path": path, "sha256": SHA} for path in paths]))
    result = run_replay("PR-20", root)
    assert result.verdict == "PASS"
    assert result.exposure["eligible_results"] == 1
    assert result.exposure["same_path_pairs"] == pairs
    assert ("vacuous" in format_replay_report(result)) == (pairs == 0)


def test_replay_does_not_infer_exposure_from_file_count(tmp_path, monkeypatch):
    root = controlled_corpus(tmp_path)
    add_result(root)
    monkeypatch.setattr("validate._result_exposure", lambda root: None)
    result = run_replay("PR-20", root)
    assert result.counts["result"] == 1
    report = format_replay_report(result)
    assert "comparison opportunities unknown" in report
    assert "vacuous" not in report


def occupy_fixture_path(root, rel):
    template = "results/RES-0001.yaml" if rel.startswith("results/") else "prereg/PRE-0001.yaml"
    record = load_yaml(root / template)
    record["id"] = Path(rel).stem
    write(root, rel, record)
    return record


@pytest.mark.parametrize("rel", [
    "prereg/PRE-9001.yaml", "results/RES-9001.yaml",
    "prereg/PRE-9002.yaml", "results/RES-9002.yaml",
    "prereg/PRE-9003.yaml", "results/RES-9003.yaml",
])
def test_replay_rejects_occupied_fixture_paths(tmp_path, rel):
    # Replacing a pinned target makes its verification stale in both
    # runs. Comparing their binding findings alone misses the overwrite.
    root = controlled_corpus(tmp_path)
    add_cast(root)
    add_result(root)
    record = occupy_fixture_path(root, rel)
    pin = verification("VER-0001", "outsider", "human-external", target=record["id"])
    pin["target_sha256"] = record_digest(record)
    write(root, "verifications/VER-0001.yaml", pin)
    assert validate(root) == []

    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL"
    assert [f.path for f in result.fixture_problems] == [rel]
    assert "occupied" in result.fixture_problems[0].message
    leg = "catch" if "9001" in rel else "compatibility"
    assert result.failed_legs == ["fixture-validity", leg]
    assert "all three corpora" not in format_replay_report(result)
    assert result.incumbent_findings == []
    assert result.counts["result"] == (2 if rel.startswith("results/") else 1)
    assert load_yaml(root / rel) == record


def test_replay_reports_all_collisions_before_planting(tmp_path, monkeypatch, capsys):
    root = controlled_corpus(tmp_path)
    add_result(root)
    for rel in ("prereg/PRE-9001.yaml", "prereg/PRE-9003.yaml"):
        occupy_fixture_path(root, rel)
    (root / "results/RES-0001.yaml").unlink()
    assert validate(root) == []

    def forbidden(*args):
        pytest.fail("neither fixture group has all its paths available")

    monkeypatch.setattr("validate._plant_result", forbidden)
    assert main(["--root", str(root), "--replay", "PR-20"]) == 1
    report = capsys.readouterr().out
    assert "Fixture validity: FAIL" in report
    assert "prereg/PRE-9001.yaml" in report
    assert "prereg/PRE-9003.yaml" in report
    assert "false-alarm evidence is the compatibility leg" not in report
    assert "VERDICT: FAIL" in report


@pytest.mark.parametrize("directory", ["participants", "hypotheses"])
@pytest.mark.parametrize("problem", ["missing", "null", "id-only"])
def test_replay_needs_a_usable_first_record_for_each_reference(tmp_path, directory, problem):
    root = controlled_corpus(tmp_path)
    folder = root / directory
    first = min(folder.glob("*.yaml"))
    if problem == "missing":
        shutil.rmtree(folder)
        expected = directory + "/"
    else:
        # An ID alone is enough to copy, but cannot resolve as a record.
        write(root, first.relative_to(root), {"id": first.stem} if problem == "id-only" else None)
        expected = first.relative_to(root).as_posix()

    result = run_replay("PR-20", root)
    assert [(f.code, f.path) for f in result.fixture_problems] == [("FIXTURE", expected)]
    assert result.verdict == "FAIL" and result.counts_ok
    assert not result.catch_ok and not result.compat_ok
    assert result.disagreements == []


@pytest.mark.parametrize("directory", ["participants", "hypotheses", "prereg", "results"])
def test_replay_rejects_misnamed_fixture_directories(tmp_path, directory, monkeypatch):
    root = controlled_corpus(tmp_path)
    actual = directory.capitalize()
    (root / directory).rename(root / actual)

    def forbidden(*args, **kwargs):
        pytest.fail("the fixture would use a differently spelled directory")

    monkeypatch.setattr("validate._plant_result", forbidden)
    result = run_replay("PR-20", root)
    assert result.verdict == "FAIL" and not result.catch_ok and not result.compat_ok
    problem, = result.fixture_problems
    assert problem.code == "FIXTURE" and problem.path == actual + "/"
    assert directory + "/" in problem.message


@pytest.mark.parametrize("occupied", [False, True])
def test_replay_can_create_absent_output_directories_but_not_replace_files(tmp_path, occupied):
    root = controlled_corpus(tmp_path)
    for directory in ("prereg", "results"):
        (root / directory).rmdir()
        if occupied:
            (root / directory).write_text("occupied", encoding="utf-8")

    result = run_replay("PR-20", root)
    if occupied:
        assert result.verdict == "FAIL"
        assert {f.path for f in result.fixture_problems} == {"prereg", "results"}
    else:
        assert result.verdict == "PASS"
        assert not (root / "prereg").exists() and not (root / "results").exists()


def test_replay_lists_bad_sources_and_occupied_paths_before_writing(tmp_path, monkeypatch, capsys):
    root = controlled_corpus(tmp_path)
    first = min((root / "participants").glob("*.yaml"))
    first.write_bytes(b"\xff")
    (root / "hypotheses/H-0001.yaml").write_text("id: [", encoding="utf-8")
    write(root, "results/RES-9002.yaml", {})

    def forbidden(*args, **kwargs):
        pytest.fail("a shared fixture source is unusable")

    monkeypatch.setattr("validate._plant_result", forbidden)
    assert main(["--root", str(root), "--replay", "PR-20"]) == 1
    report = capsys.readouterr().out
    assert "Fixture validity: FAIL" in report and "VERDICT: FAIL" in report
    for name in (first.relative_to(root).as_posix(), "hypotheses/H-0001.yaml", "results/RES-9002.yaml"):
        assert name in report


def test_replay_keeps_unrelated_historical_errors_separate(tmp_path):
    root = controlled_corpus(tmp_path)
    write(root, "hypotheses/H-9999.yaml", {})
    result = run_replay("PR-20", root)
    assert any(f.path == "hypotheses/H-9999.yaml" for f in result.incumbent_findings)
    assert result.verdict == "PASS" and not result.fixture_problems

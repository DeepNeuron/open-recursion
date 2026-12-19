"""Seeded-violation tests for tools/validate.py.

Each test copies the repository, plants one violation, and checks that the
validator reports the expected rule code. A rule without a test here is a
rule nobody has shown to work.
"""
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


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    shutil.copytree(REPO, root, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    return root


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
])
def test_duplicate_keys_in_flow_mappings_are_rejected(tmp_path, mapping):
    path = tmp_path / "nested.yaml"
    path.write_text(f"entries: [{mapping}]\n", encoding="utf-8")
    with pytest.raises(yaml.YAMLError, match="duplicate key"):
        load_yaml(path)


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
    path = repo / "CONSTITUTION.md"
    path.write_text(path.read_text().replace("class: constitutional-principle\n", ""))
    assert "CLASS" in codes(repo)


@pytest.mark.parametrize("value", ["[constitutional-principle]", "{name: constitutional-principle}"])
def test_collection_class_does_not_hide_later_findings(repo, value, capsys):
    path = repo / "CONSTITUTION.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("class: constitutional-principle", f"class: {value}"), encoding="utf-8")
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
    path = repo / "CONSTITUTION.md"
    path.write_text(path.read_text().replace("class: constitutional-principle", "class: scientific-hypothesis"))
    assert "CLASS" in codes(repo)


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

def controlled_corpus(tmp_path):
    """A minimal corpus assembled by the test, so counts and replay
    outcomes do not depend on which records the checkout happens to
    hold. The schemas, the authority file, the governed documents, the
    participants, their disclosures and H-0001 are copied from the
    real corpus. Every other record directory starts empty, so the
    result count is zero by construction."""
    root = tmp_path / "corpus"
    shutil.copytree(REPO / "schemas", root / "schemas")
    (root / "governance").mkdir(parents=True)
    shutil.copy2(REPO / "governance" / "authority.yaml",
                 root / "governance" / "authority.yaml")
    for name in ("CONSTITUTION.md", "GOVERNANCE.md",
                 "GOVERNANCE_LIMITATIONS.md", "AGENTS.md"):
        if (REPO / name).is_file():
            shutil.copy2(REPO / name, root / name)
    for directory in RECORD_DIRS:
        (root / directory).mkdir(exist_ok=True)
    for directory in ("participants", "constraints"):
        for path in sorted((REPO / directory).glob("*.yaml")):
            shutil.copy2(path, root / directory / path.name)
    # Other hypotheses can refer to preregistrations outside this corpus.
    shutil.copy2(REPO / "hypotheses/H-0001.yaml", root / "hypotheses/H-0001.yaml")
    return root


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

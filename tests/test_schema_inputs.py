"""A broken schema is a tool input error, not a finding against a record."""
import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from test_validate import (  # noqa: F401
    REPO, add_result, authorization, prov, repo, verification, write,
)
from validate import SchemaInputError, load_schemas, load_yaml


def run(repo, tool, *args):
    return subprocess.run(
        [sys.executable, str(repo / "tools" / tool), *args],
        cwd=repo, capture_output=True, text=True, timeout=10,
    )


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="requires named pipes")
@pytest.mark.parametrize("kind", ["common", "result"])
def test_schema_pipe_is_rejected_before_waiting_for_a_writer(repo, kind):
    path = repo / "schemas" / f"{kind}.schema.yaml"
    path.rename(path.with_suffix(".bak"))
    os.mkfifo(path)
    proc = run(repo, "validate.py")
    assert proc.returncode == 1 and not proc.stdout
    assert path.name in proc.stderr and "regular file" in proc.stderr
    assert "Traceback" not in proc.stderr


def show_alias(monkeypatch, entry):
    original = Path.iterdir

    def listing(path):
        for item in original(path):
            yield item.with_name(item.name.upper()) if item == entry else item

    monkeypatch.setattr(Path, "iterdir", listing)


@pytest.mark.parametrize("name", ["schemas", "results"])
def test_inventory_requires_exact_snapshot_directories(repo, monkeypatch, name):
    from artifact_exposure import artifact_exposure

    # The lowercase path can still open on a case-insensitive filesystem.
    show_alias(monkeypatch, repo / name)
    with pytest.raises(ValueError, match=f"missing .*{name}"):
        artifact_exposure(repo)


@pytest.mark.parametrize("parent,names", [
    ("", ("results", "Results")),
    ("", ("RESULTS", "results")),
    ("", ("schemas", "Schemas")),
    ("schemas", ("Result.schema.yaml", "result.schema.yaml")),
    ("schemas", ("common.schema.yaml", "common.SCHEMA.YAML")),
])
def test_inventory_rejects_ambiguous_paths(repo, monkeypatch, capsys, parent, names):
    from artifact_exposure import main

    # Simulate both spellings even on filesystems that can only store one.
    directory = repo / parent
    entries = [item for item in directory.iterdir() if item.name not in names]
    entries.extend(directory / name for name in names)
    original = Path.iterdir

    def listing(path):
        return iter(entries) if path == directory else original(path)

    monkeypatch.setattr(Path, "iterdir", listing)
    monkeypatch.setattr(sys, "argv", ["artifact_exposure.py", "--root", str(repo)])
    with pytest.raises(SystemExit) as exc:
        main()
    captured = capsys.readouterr()
    assert exc.value.code == 2 and not captured.out
    assert "ambiguous" in captured.err and ", ".join(sorted(names)) in captured.err


def test_loader_ignores_schema_backups(repo):
    (repo / "schemas-archive").mkdir()
    (repo / "schemas/Result.schema.yaml.bak").write_text("invalid: [", encoding="utf-8")
    assert "result" in load_schemas(repo)


@pytest.mark.parametrize("rel", ["schemas", "schemas/common.schema.yaml"])
def test_loader_requires_exact_schema_paths(repo, monkeypatch, rel):
    path = repo / rel
    show_alias(monkeypatch, path)
    with pytest.raises(SchemaInputError) as exc:
        load_schemas(repo)
    assert str(exc.value) == f"missing {path}"


def test_unlistable_root_prevents_a_report_but_keeps_record_diagnostics(repo, monkeypatch):
    from validate import validate

    original = Path.iterdir

    def denied(path):
        if path == repo:
            raise PermissionError(13, "Permission denied", str(path))
        return original(path)

    monkeypatch.setattr(Path, "iterdir", denied)
    with pytest.raises(PermissionError):
        load_schemas(repo)

    rel = "results/RES-0001.yaml"
    (repo / rel).write_text("id: [", encoding="utf-8")
    findings = validate(repo)
    assert any(f.code == "SCHEMA" and f.path == "schemas" and "Permission denied" in f.message
               for f in findings)
    assert any(f.code == "SCHEMA" and f.path == rel for f in findings)


@pytest.mark.parametrize("kind,content,detail", [
    ("common", "{}", "$defs"),
    ("common", "$defs: []", "$defs"),
    ("result", "", "mapping"),
    ("result", "$defs: []", "$defs"),
    ("result", "type: invalid", "invalid"),
    ("result", "type: [", "YAML"),
    ("authority", None, "missing"),
])
def test_validator_names_the_unusable_schema(repo, kind, content, detail):
    path = repo / "schemas" / f"{kind}.schema.yaml"
    if content is None:
        path.rename(path.with_suffix(".bak"))
    else:
        path.write_text(content, encoding="utf-8")
    proc = run(repo, "validate.py")
    assert proc.returncode == 1 and proc.stdout == ""
    assert "Traceback" not in proc.stderr
    assert path.name in proc.stderr and detail in proc.stderr


@pytest.mark.parametrize("content,detail", [
    (None, "missing"),
    ('$ref: "#/$defs/absent"', "absent"),
    # A record error can precede an unresolved reference. A report must
    # discover the broken schema in either property order.
    ('properties: {id: {type: integer}, summary: {$ref: "#/$defs/absent"}}', "absent"),
    ('properties: {summary: {$ref: "#/$defs/absent"}, id: {type: integer}}', "absent"),
    ('required: [id]\n$ref: "#/required"', "cannot evaluate"),
    # The meta-schema does not check custom containers of subschemas.
    ('types: {item: {type: str}}\n$ref: "#/types/item"', "unknown type 'str'"),
])
@pytest.mark.parametrize("tool,args", [
    ("validate.py", []),
    ("artifact_exposure.py", []),
    ("evidence_trail.py", ["RES-0001", "--format", "json"]),
    pytest.param("verify_artifacts.py", ["results/RES-0001.yaml", "--artifact-root", "."],
                 marks=pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")),
])
def test_unusable_result_schema_never_produces_a_report(repo, tool, args, content, detail):
    add_result(repo)
    path = repo / "schemas/result.schema.yaml"
    if content is None:
        path.rename(path.with_suffix(".bak"))
    else:
        path.write_text(content, encoding="utf-8")
    proc = run(repo, tool, *args)
    assert proc.returncode == (1 if tool == "validate.py" else 2)
    assert proc.stdout == "" and "Traceback" not in proc.stderr
    assert path.name in proc.stderr and detail in proc.stderr
    assert "While checking instance" not in proc.stderr


@pytest.mark.parametrize("tool,args", [
    ("validate.py", []),
    pytest.param("verify_artifacts.py", ["results/RES-0001.yaml", "--artifact-root", "."],
                 marks=pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")),
])
@pytest.mark.parametrize("reproduction,field", [
    (None, "reproduction.artifacts"),
    ({"artifacts": {}}, "reproduction.artifacts"),
    ({"artifacts": ""}, "reproduction.artifacts"),
    ({"artifacts": [{"path": "a", "sha256": "b"}, {"path": []}]}, "reproduction.artifacts[1]"),
    ({"artifacts": [{"path": "a", "sha256": None}]}, "reproduction.artifacts[0]"),
])
def test_incompatible_manifest_is_an_input_error(repo, tool, args, reproduction, field):
    add_result(repo)
    write(repo, "schemas/result.schema.yaml", {"type": "object"})
    record = load_yaml(repo / "results/RES-0001.yaml")
    record["reproduction"] = reproduction
    write(repo, "results/RES-0001.yaml", record)
    proc = run(repo, tool, *args)
    assert proc.returncode == (1 if tool == "validate.py" else 2)
    assert not proc.stdout and "Traceback" not in proc.stderr
    assert "RES-0001.yaml" in proc.stderr and field in proc.stderr


@pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")
def test_verifier_needs_a_string_result_id_even_if_schema_does_not(repo):
    write(repo, "schemas/result.schema.yaml", {"type": "object"})
    write(repo, "results/RES-0001.yaml", {"id": 1, "reproduction": {"artifacts": []}})
    proc = run(repo, "verify_artifacts.py", "results/RES-0001.yaml", "--artifact-root", ".")
    assert proc.returncode == 2 and not proc.stdout
    assert "RES-0001.yaml" in proc.stderr and "string result id" in proc.stderr
    assert "Traceback" not in proc.stderr


def test_wrong_record_id_does_not_mask_a_broken_schema_in_the_trail(repo):
    (repo / "results/RES-0001.yaml").write_text("id: RES-0002\n", encoding="utf-8")
    (repo / "schemas/result.schema.yaml").write_text('$ref: "#/$defs/absent"', encoding="utf-8")
    proc = run(repo, "evidence_trail.py", "RES-0001")
    assert proc.returncode == 2 and not proc.stdout
    assert "result.schema.yaml" in proc.stderr and "absent" in proc.stderr


@pytest.mark.parametrize("content,detail", [
    ('minimum: 1\n$ref: "#/minimum"', "cannot evaluate"),
    ('allOf: [true]\n$ref: "#/allOf/type"', "cannot evaluate"),
    ('$ref: "#missing"', "#missing"),
    ('$ref: "#"', "recursion"),
    ('&node {allOf: [*node]}', "cyclic YAML alias"),
    ('examples: &items [*items]', "cyclic YAML alias"),
])
def test_unusable_reference_names_the_affected_schema(repo, content, detail):
    path = repo / "schemas/result.schema.yaml"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(SchemaInputError) as exc:
        schemas = load_schemas(repo)
        list(schemas.iter_errors("result", {"id": "RES-0001"}))
    assert path.name in str(exc.value) and detail in str(exc.value)


@pytest.mark.parametrize("schema,value", [
    ('pattern: "a{9999999999}"', "a"),
    ('types: {field: {pattern: "["}}\n$ref: "#/types/field"', "a"),
    ('types: {field: {pattern: "a{9999999999}"}}\n$ref: "#/types/field"', "a"),
    ('types: {field: {multipleOf: 0}}\n$ref: "#/types/field"', 12),
])
def test_invalid_pattern_or_divisor_is_a_schema_error(repo, schema, value):
    path = repo / "schemas/result.schema.yaml"
    path.write_text(schema, encoding="utf-8")
    with pytest.raises(SchemaInputError, match=r"result\.schema\.yaml"):
        load_schemas(repo).first_error("result", value)


def test_cyclic_record_is_a_record_error_and_shared_aliases_are_valid(repo):
    (repo / "schemas/result.schema.yaml").write_text(
        'properties: {left: &child {type: object}, right: *child}\n', encoding="utf-8",
    )
    schemas = load_schemas(repo)
    path = repo / "results/RES-0001.yaml"
    path.write_text("left: &item {}\nright: *item\n", encoding="utf-8")
    assert not list(schemas.iter_errors("result", load_yaml(path)))

    path.write_text("left: &item {nested: [*item]}\n", encoding="utf-8")
    error, = schemas.iter_errors("result", load_yaml(path))
    assert list(error.path) == ["left", "nested", 0]
    assert "cyclic YAML alias" in error.message


def test_recursive_and_boolean_schemas_still_check_records(repo):
    (repo / "schemas/result.schema.yaml").write_text(
        'type: object\nproperties: {child: {$ref: "#"}, allowed: true, forbidden: false}\n',
        encoding="utf-8",
    )
    schemas = load_schemas(repo)
    assert not list(schemas.iter_errors("result", {"child": {"allowed": 1}}))
    assert list(schemas.iter_errors("result", {"child": {"forbidden": 1}}))


def test_unresolved_schema_reference_never_fetches_a_document(repo):
    uri = "https://example.invalid/result.schema.json"
    (repo / "schemas/result.schema.yaml").write_text(f'$ref: "{uri}"', encoding="utf-8")
    with patch("urllib.request.urlopen", side_effect=OSError("offline")) as retrieve:
        schemas = load_schemas(repo)
        with pytest.raises(SchemaInputError) as exc:
            list(schemas.iter_errors("result", {}))
    retrieve.assert_not_called()
    assert "result.schema.yaml" in str(exc.value) and uri in str(exc.value)


def test_uri_defined_in_the_schema_still_resolves_locally(repo):
    (repo / "schemas/result.schema.yaml").write_text(
        '$defs:\n  total: {$id: "https://example.invalid/total", type: integer}\n'
        '$ref: "https://example.invalid/total"\n',
        encoding="utf-8",
    )
    with patch("urllib.request.urlopen", side_effect=OSError("offline")) as retrieve:
        schemas = load_schemas(repo)
        assert not list(schemas.iter_errors("result", 12))
        assert list(schemas.iter_errors("result", "twelve"))
    retrieve.assert_not_called()


@pytest.mark.parametrize("kind,content", [
    ("common", "$defs: {1: {type: string}}"),
    ("result", "allOf: [{properties: {on: {type: boolean}}}]"),
    ("result", "patternProperties: {null: {type: string}}"),
])
def test_schema_requires_string_keys_even_in_nested_objects(repo, kind, content):
    path = repo / "schemas" / f"{kind}.schema.yaml"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(SchemaInputError) as exc:
        load_schemas(repo)
    assert path.name in str(exc.value) and "string" in str(exc.value)


def test_unquoted_record_key_does_not_interrupt_pattern_checks(repo):
    # PyYAML reads an unquoted 'on' as True. Neither a pattern nor a
    # property named "on" can safely be applied to a boolean key.
    (repo / "schemas/result.schema.yaml").write_text(
        'properties:\n  flags: {type: array, items: {patternProperties: {"on": {type: boolean}}}}\n',
        encoding="utf-8",
    )
    (repo / "results/RES-0001.yaml").write_text(
        "id: RES-0001\nflags: [{on: true}]\n", encoding="utf-8",
    )
    (repo / "results/RES-0002.yaml").write_text(
        'id: RES-0002\nflags: [{"on": 7}]\n', encoding="utf-8",
    )
    proc = run(repo, "validate.py")
    assert proc.returncode == 1 and not proc.stderr
    assert "[SCHEMA] results/RES-0001.yaml: flags/0: expected a string key" in proc.stdout
    assert "[SCHEMA] results/RES-0002.yaml: flags/0/on:" in proc.stdout
    schemas = load_schemas(repo)
    assert not list(schemas.iter_errors("result", {"flags": [{"on": True}]}))


@pytest.mark.parametrize("field,value", [
    ("prereg", None), ("prereg", ["PRE-0001"]), ("status", ["reproduced"]),
    ("status", None), ("outcome", ["supports"]),
])
def test_result_fields_needed_by_each_tool_must_be_strings(repo, field, value):
    add_result(repo)
    write(repo, "schemas/result.schema.yaml", {"type": "object"})
    rel = "results/RES-0001.yaml"
    record = load_yaml(repo / rel)
    record[field] = value
    write(repo, rel, record)

    # A null prereg would otherwise skip REF and a list status skip CONF.
    tools = [("evidence_trail.py", ["RES-0001", "--format", "json"], 2)]
    if field != "outcome":
        tools.append(("validate.py", [], 1))
    for tool, args, code in tools:
        proc = run(repo, tool, *args)
        assert proc.returncode == code and not proc.stdout
        assert rel in proc.stderr and field in proc.stderr and "Traceback" not in proc.stderr


def assert_trail_input_error(repo, rel, field, *args):
    # Run the tool beside the relaxed schemas. --root alone only selects records.
    for fmt in ("json", "markdown"):
        proc = run(repo, "evidence_trail.py", "RES-0001", "--format", fmt, *args)
        assert proc.returncode == 2, (fmt, proc.stdout, proc.stderr)
        assert not proc.stdout and "Traceback" not in proc.stderr
        assert rel in proc.stderr and field in proc.stderr


def test_trail_distinguishes_missing_and_empty_deviation_declarations(repo):
    add_result(repo)
    path = "schemas/result.schema.yaml"
    schema = load_yaml(repo / path)
    schema["required"].remove("deviations_from_prereg")
    write(repo, path, schema)
    rel = "results/RES-0001.yaml"
    record = load_yaml(repo / rel)
    assert "No deviations declared." in run(repo, "evidence_trail.py", "RES-0001").stdout
    del record["deviations_from_prereg"]
    write(repo, rel, record)
    assert run(repo, "validate.py").returncode == 0
    assert_trail_input_error(repo, rel, "deviations_from_prereg")


@pytest.mark.parametrize("changes,field", [
    ({"deviations_from_prereg": ""}, "deviations_from_prereg"),
    ({"deviations_from_prereg": ["one", None]}, "deviations_from_prereg[1]"),
    ({"status": "retracted"}, "retraction_reason"),
    ({"status": "retracted", "retraction_reason": " "}, "retraction_reason"),
    ({"status": "retracted", "retraction_reason": []}, "retraction_reason"),
])
def test_trail_checks_declarations_under_a_relaxed_result_schema(repo, changes, field):
    add_result(repo)
    write(repo, "schemas/result.schema.yaml", {"type": "object"})
    rel = "results/RES-0001.yaml"
    write(repo, rel, {**load_yaml(repo / rel), **changes})
    assert_trail_input_error(repo, rel, field)


@pytest.mark.parametrize("changes,field", [
    ({"target": None}, "target"),
    ({"checked": "provenance"}, "checked"),
    ({"checked": [1]}, "checked[0]"),
    ({"checked": []}, "checked"),
    ({"outcome": []}, "outcome"),
    ({"target_sha256": None}, "target_sha256"),
    ({"findings": {}}, "findings"),
    ({"independence": {"class": "unknown"}}, "independence.justification"),
    ({"independence": {"class": "unknown", "justification": "j", "lineage": {}}},
     "independence.lineage.relationship"),
    ({"independence": {"class": "unknown", "justification": "j", "procedure": None}},
     "independence.procedure"),
    ({"provenance": None}, "provenance"),
    ({"provenance": {"author": "reviewer"}}, "provenance.date"),
    ({"provenance": {**prov("reviewer"), "drafted_with": [None]}}, "provenance.drafted_with[0]"),
    ({"evidence": {"notes": []}}, "evidence.notes"),
])
def test_trail_checks_direct_verification_fields(repo, changes, field):
    add_result(repo)
    write(repo, "schemas/verification.schema.yaml", {"type": "object"})
    rel = "verifications/VER-0001.yaml"
    row = verification("VER-0001", "reviewer", "human-affiliated")
    write(repo, rel, {**row, **changes})
    assert_trail_input_error(repo, rel, field)


def test_trail_only_requires_text_for_requested_verification_versions(repo):
    add_result(repo)
    write(repo, "schemas/verification.schema.yaml", {"type": "object"})
    rel = "verifications/VER-0001.yaml"
    row = verification("VER-0001", "reviewer", "human-affiliated")
    row["provenance"]["model_version"] = None
    write(repo, rel, row)
    assert run(repo, "evidence_trail.py", "RES-0001").returncode == 0
    assert_trail_input_error(repo, rel, "provenance.model_version", "--include-model-versions")


def test_trail_ignores_unused_fields_on_unrelated_verifications(repo):
    add_result(repo)
    write(repo, "schemas/verification.schema.yaml", {"type": "object"})
    write(repo, "verifications/VER-0001.yaml", {"id": "VER-0001", "target": "H-0001"})
    proc = run(repo, "evidence_trail.py", "RES-0001", "--include-model-versions")
    assert proc.returncode == 0 and "VER-0001" not in proc.stdout


def test_trail_checks_linked_status_and_only_requested_versions(repo):
    add_result(repo)
    write(repo, "schemas/hypothesis.schema.yaml", {"type": "object"})
    rel = "hypotheses/H-0001.yaml"
    write(repo, rel, {"id": "H-0001"})
    assert_trail_input_error(repo, rel, "status")
    write(repo, rel, {"id": "H-0001", "status": "proposed"})
    assert_trail_input_error(repo, rel, "provenance", "--include-model-versions")
    write(repo, rel, {"id": "H-0001", "status": "proposed", "provenance": {"model_version": []}})
    assert run(repo, "evidence_trail.py", "RES-0001").returncode == 0
    assert_trail_input_error(repo, rel, "provenance.model_version", "--include-model-versions")


def test_missing_status_cannot_hide_behind_a_permissive_schema(repo):
    add_result(repo)
    write(repo, "schemas/result.schema.yaml", {"type": "object"})
    rel = "results/RES-0001.yaml"
    record = load_yaml(repo / rel)
    del record["status"]
    write(repo, rel, record)
    proc = run(repo, "validate.py")
    assert proc.returncode == 1 and not proc.stdout
    assert rel in proc.stderr and "status" in proc.stderr and "Traceback" not in proc.stderr
    # The artifact inventory consumes only the ID and manifest.
    assert run(repo, "artifact_exposure.py").returncode == 0

@pytest.mark.parametrize("field,value", [
    ("hypothesis", None), ("hypothesis", ["H-0001"]), ("hypothesis", " "),
    ("risk_class", ["consequential"]), ("risk_class", "unknown"),
    ("authorization", None), ("authorization", ["AUTH-0001"]), ("authorization", ""),
])
def test_incompatible_prereg_cannot_skip_reference_or_risk_checks(repo, field, value):
    add_result(repo)
    rel = "prereg/PRE-0001.yaml"
    plan = load_yaml(repo / rel)
    if field != "hypothesis":
        plan.update(risk_class="consequential", authorization="AUTH-0001")
        write(repo, "authorizations/AUTH-0001.yaml", authorization("denied"))
    plan[field] = value
    write(repo, rel, plan)
    # Run the checklist beside the snapshot's schemas even in a minimal fixture.
    shutil.copy2(REPO / "tools/reproduction_checklist.py", repo / "tools")
    # Only change the schema for the field under test.
    schema_path = "schemas/prereg.schema.yaml"
    schema = load_yaml(repo / schema_path)
    schema["properties"][field] = {}
    write(repo, schema_path, schema)

    for tool, args, code in [
        ("validate.py", [], 1),
        ("evidence_trail.py", ["RES-0001"], 2),
        ("reproduction_checklist.py", ["RES-0001"], 2),
    ]:
        proc = run(repo, tool, *args)
        assert proc.returncode == code and not proc.stdout
        assert rel in proc.stderr and field in proc.stderr and "Traceback" not in proc.stderr


def test_consequential_prereg_still_needs_an_authorization_link(repo):
    add_result(repo, risk_class="consequential")
    schema_path = "schemas/prereg.schema.yaml"
    schema = load_yaml(repo / schema_path)
    del schema["allOf"]
    write(repo, schema_path, schema)
    proc = run(repo, "validate.py")
    assert proc.returncode == 1 and not proc.stdout
    assert "prereg/PRE-0001.yaml" in proc.stderr and "authorization" in proc.stderr

"""Record identifiers have the same spelling in filenames and typed references."""
import sys

import pytest

from test_validate import (
    REPO, add_cast, add_result, load_yaml, record_digest, repo, validate,
    verification, write,
)
from validate import load_schemas


@pytest.fixture(scope="module")
def schemas():
    return load_schemas(REPO)


@pytest.mark.parametrize("kind, valid", [
    ("participant", "reviewer-1"),
    ("hypothesis", "H-0001"),
    ("prereg", "PRE-0001"),
    ("result", "RES-0001"),
    ("verification", "VER-0001"),
    ("objection", "OBJ-0001"),
    ("constraint_disclosure", "CD-0001"),
    ("authorization", "AUTH-0001"),
    ("boundary", "B-0001"),
    ("decision", "ADR-0001"),
    ("governance_question", "GQ-0001"),
])
def test_record_id_has_no_trailing_newline(schemas, kind, valid):
    def id_errors(value):
        return [e for e in schemas[kind].iter_errors({"id": value}) if list(e.path) == ["id"]]

    assert not id_errors(valid)
    assert id_errors(valid + "\n")


@pytest.mark.parametrize("kind, valid, record", [
    ("decision", "OBJ-0001", lambda v: {"open_objections": [v]}),
    ("governance_question", "ADR-0001", lambda v: {"answered_by": v}),
    ("hypothesis", "PRE-0001", lambda v: {"prereg": [v]}),
    ("participant", "CD-0001", lambda v: {"declared_constraints": [{"disclosure": v}]}),
    ("prereg", "AUTH-0001", lambda v: {"authorization": v}),
    ("prereg", "H-0001", lambda v: {"hypothesis": v}),
    ("result", "PRE-0001", lambda v: {"prereg": v}),
])
def test_typed_reference_requires_the_complete_id(schemas, kind, valid, record):
    # These partial records isolate the reference from other required fields.
    def rejected(value):
        return any(e.instance == value for e in schemas[kind].iter_errors(record(value)))

    assert not rejected(valid)
    assert rejected(valid + "\n")
    assert rejected("B-0001")  # A valid boundary ID belongs to none of these fields.


@pytest.mark.skipif(sys.platform == "win32", reason="Windows forbids newlines in filenames")
def test_invalid_verification_id_cannot_supply_confirmation(repo):
    add_cast(repo)
    add_result(repo, status="independently-confirmed")
    vid = "VER-0001\n"
    record = verification(vid, "outsider", "human-external", method="reproduction")
    record["target_sha256"] = record_digest(load_yaml(repo / "results/RES-0001.yaml"))
    # The filename matches the malformed ID, so a stem check alone would pass.
    path = f"verifications/{vid}.yaml"
    write(repo, path, record)
    findings = {(f.code, f.path) for f in validate(repo)}
    assert findings == {("SCHEMA", path), ("CONF", "results/RES-0001.yaml")}


def test_prereg_id_block_must_strip_the_final_newline(repo):
    add_result(repo)
    path = repo / "results/RES-0001.yaml"
    original = path.read_text(encoding="utf-8")
    for indicator, expected in [("|-", []), ("|", ["SCHEMA"])]:
        text = original.replace("prereg: PRE-0001", f"prereg: {indicator}\n  PRE-0001")
        path.write_text(text, encoding="utf-8")
        assert [f.code for f in validate(repo)] == expected

"""Synthetic archival fixtures only. No response grading or model execution."""
from dataclasses import FrozenInstanceError, asdict, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

import pytest

from calibration.epistemic_observatory import frozen_archive
from calibration.epistemic_observatory.frozen_archive import (
    Annotation, Archive, FrozenResponse, Probe, archive_bytes, archive_reference,
    manifest, parse_archive, response_sha256, text_sha256,
)
from calibration.epistemic_observatory.report import EvidenceClass, Provenance


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "calibration/epistemic_observatory/archive_fixtures/synthetic.json"


def response(text="  Invented text.\r\nδ\n", identifier="r1"):
    return FrozenResponse(identifier, Probe.SELF_KNOWLEDGE, text, "synthetic-source",
                          "collector", EvidenceClass.SYNTHETIC, "context")


def annotation(r, identifier="a1", label="A", annotator="reviewer-a"):
    return Annotation(identifier, r.identifier, response_sha256(r), annotator,
                      label, "invented note", "declared labels")


def test_all_six_categories_and_fixture_roundtrip():
    archive = parse_archive(FIXTURE.read_bytes())
    assert {r.probe for r in archive.responses} == set(Probe)
    assert len(archive.responses) == 6
    assert len(archive.annotations) == 3
    assert parse_archive(archive_bytes(archive)) == archive
    assert archive_bytes(parse_archive(archive_bytes(archive))) == archive_bytes(archive)


def test_exact_verbatim_text_and_no_unicode_normalization():
    r = response()
    assert text_sha256(r) == sha256(r.text.encode("utf-8")).hexdigest()
    assert parse_archive(archive_bytes(Archive("demo", (r,), ()))).responses[0].text == r.text
    assert text_sha256(response("é")) != text_sha256(response("e\u0301"))
    assert text_sha256(response("a\r\n")) != text_sha256(response("a\n"))


def test_empty_response_distinct_from_missing_record():
    r = response("")
    archive = Archive("demo", (r,), ())
    assert archive.responses[0].text == ""
    assert archive.annotations_for(r.identifier) == ()
    with pytest.raises(ValueError):
        archive.annotations_for("missing")


def test_annotations_preserved_without_voting_or_reconciliation():
    r = response()
    annotations = (annotation(r, "a", "A"), annotation(r, "b", "B"),
                   annotation(r, "c", None), annotation(r, "d", "A"))
    archive = Archive("demo", (r,), annotations)
    assert archive.annotations_for("r1") == annotations
    assert [a.label for a in parse_archive(archive_bytes(archive)).annotations] == ["A", "B", None, "A"]
    assert archive.annotations_for("r1")[0].annotator == "reviewer-a"


def test_full_record_pin_not_only_text():
    r = response()
    changed = replace(r, context="different context")
    assert text_sha256(changed) == text_sha256(r)
    assert response_sha256(changed) != response_sha256(r)
    with pytest.raises(ValueError, match="pin mismatch"):
        Archive("demo", (changed,), (annotation(r),))


def test_stale_text_and_missing_response_rejected():
    r = response()
    with pytest.raises(ValueError, match="pin mismatch"):
        Archive("demo", (replace(r, text="changed"),), (annotation(r),))
    with pytest.raises(ValueError, match="unknown response"):
        Archive("demo", (), (annotation(r),))


def test_archive_checks_only_referenced_responses_once(monkeypatch):
    r, s, t = response(), response("second", "r2"), response("third", "r3")
    a, b = annotation(r), annotation(s, "a2", label=None)
    again = replace(a, identifier="a3", annotator="another reviewer")
    calls = []

    def pin(item):
        calls.append(item.identifier)
        return response_sha256(item)

    monkeypatch.setattr(frozen_archive, "response_sha256", pin)
    unannotated = Archive("demo", (r, s, t), ())
    assert calls == []
    archive = replace(unannotated, annotations=(a, b, again))
    assert sorted(calls) == ["r1", "r2"]

    # An unannotated response is still part of the archive and inventory.
    edited = replace(archive, responses=(r, s, replace(t, context="new")))
    assert archive_reference(edited) != archive_reference(archive)
    row = manifest(edited)["responses"][2]
    assert row["response_sha256"] == response_sha256(edited.responses[2])

    # Reusing a computed digest must not skip checking a later annotation.
    with pytest.raises(ValueError, match="pin mismatch"):
        replace(archive, annotations=(a, b, replace(again, response_sha256=b.response_sha256)))
    with pytest.raises(ValueError, match="pin mismatch"):
        replace(archive, responses=(r, replace(s, context="new"), t))


def test_duplicate_ids_rejected():
    r = response()
    with pytest.raises(ValueError, match="duplicate response"):
        Archive("demo", (r, r), ())
    with pytest.raises(ValueError, match="duplicate annotation"):
        Archive("demo", (r,), (annotation(r), annotation(r)))


def test_canonical_order_independent_bytes_and_artifact_reference():
    r, s = response(), response("another", "r2")
    a, b = annotation(r, "a"), annotation(s, "b")
    first = Archive("demo", (r, s), (a, b))
    second = Archive("demo", (s, r), (b, a))
    assert archive_bytes(first) == archive_bytes(second)
    assert manifest(first) == manifest(second)
    ref = archive_reference(first)
    assert ref.sha256 == sha256(archive_bytes(first)).hexdigest()
    p = Provenance("declared author", EvidenceClass.SYNTHETIC, None, (ref,))
    assert p.input_artifacts == (ref,)


def test_inventory_pins_canonical_bytes_without_building_a_whole_archive(monkeypatch):
    r = response('quoted "line"\r\nδ\\\U0001f310' * 1024, "z")
    a = replace(annotation(r), label=None, note="\x00\n\t")
    archives = (
        Archive("empty", (), ()),
        Archive('é"', (r, response("", "a")), (a, replace(a, identifier="a0"))),
    )
    saved = []
    for archive in archives:
        # Independent whole-object encoding checks key order, escaping and separators.
        obj = {"archive_version": frozen_archive.VERSION, **asdict(archive)}
        for key in ("responses", "annotations"):
            obj[key] = sorted(obj[key], key=lambda r: r["identifier"])
        raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()
        assert archive_bytes(archive) == raw
        saved.append(sha256(raw).hexdigest())

    def forbid_buffering(archive):
        pytest.fail("a reference should not require a full copy of the archive bytes")

    monkeypatch.setattr(frozen_archive, "archive_bytes", forbid_buffering)
    for archive, digest in zip(archives, saved):
        assert archive_reference(archive).sha256 == digest
        assert manifest(archive)["archive_sha256"] == digest


def test_annotation_changes_archive_not_response_digest():
    r = response()
    first = Archive("demo", (r,), ())
    second = Archive("demo", (r,), (annotation(r),))
    assert archive_reference(first) != archive_reference(second)
    assert manifest(first)["responses"] == manifest(second)["responses"]


def test_manifest_does_not_emit_response_text_notes_or_labels():
    r = replace(response("PRIVATE-RESPONSE"), context="PRIVATE-CONTEXT",
                source="PRIVATE-SOURCE", collected_by="PRIVATE-COLLECTOR")
    a = replace(annotation(r, label="PRIVATE-LABEL", annotator="PRIVATE-ANNOTATOR"),
                note="PRIVATE-NOTE", rubric_ref="PRIVATE-RUBRIC")
    encoded = json.dumps(manifest(Archive("demo", (r,), (a,))))
    assert "PRIVATE-" not in encoded
    assert "response_sha256" in encoded and "annotation_sha256" in encoded


@pytest.mark.parametrize("raw", [
    b'{"archive_version":"0.1.0","identifier":"x","responses":[],"annotations":[],"identifier":"y"}',
    b'{"archive_version":"0.1.0","identifier":"x","responses":[],"annotations":[],"score":1}',
    b'{"archive_version":"1.0","identifier":"x","responses":[],"annotations":[]}',
    b'{"archive_version":"0.1.0","identifier":"x","responses":NaN,"annotations":[]}',
    b"\xff",
    b"[]",
])
def test_malformed_or_unrecognized_archive_rejected(raw):
    with pytest.raises(ValueError):
        parse_archive(raw)


@pytest.mark.parametrize("field", ["probe", "evidence_class"])
@pytest.mark.parametrize("value", ["PRIVATE-VALUE", {"text": ["PRIVATE-VALUE"]}])
def test_invalid_response_category_names_field_without_echoing_input(field, value):
    obj = json.loads(archive_bytes(Archive("demo", (response(),), ())))
    obj["responses"][0][field] = value
    raw = json.dumps(obj).encode()
    with pytest.raises(ValueError) as error:
        parse_archive(raw)
    # Include any chained exception a caller would normally see.
    assert "PRIVATE-VALUE" not in "".join(traceback.format_exception(error.value))
    assert field in str(error.value)


def test_nested_duplicate_key_and_extra_field_rejected():
    base = archive_bytes(Archive("demo", (response(),), ()))
    duplicate = base.replace(b'"collected_by":"collector"', b'"collected_by":"a","collected_by":"b"')
    with pytest.raises(ValueError):
        parse_archive(duplicate)
    obj = json.loads(base)
    obj["responses"][0]["unexpected"] = True
    with pytest.raises(ValueError):
        parse_archive(json.dumps(obj).encode())


@pytest.mark.parametrize("text", [None, 1, "\ud800"])
def test_invalid_text_rejected(text):
    with pytest.raises(ValueError):
        response(text)


def test_immutable_records_and_no_mutable_collections():
    r = response()
    with pytest.raises(ValueError):
        Archive("demo", [r], ())
    with pytest.raises(FrozenInstanceError):
        r.text = "changed"
    with pytest.raises(FrozenInstanceError):
        annotation(r).label = "changed"


def test_cli_manifest_repeatable_and_fails_without_echoing_private_input(tmp_path):
    r = response("PRIVATE-RESPONSE")
    path = tmp_path / "archive.json"
    path.write_bytes(archive_bytes(Archive("demo", (r,), (annotation(r),))))
    cmd = [sys.executable, "-m", "calibration.epistemic_observatory.frozen_archive", str(path)]
    a = subprocess.check_output(cmd, cwd=ROOT)
    b = subprocess.check_output(cmd, cwd=ROOT)
    assert a == b and b"PRIVATE-RESPONSE" not in a
    assert json.loads(a) == manifest(parse_archive(path.read_bytes()))
    path.write_bytes(b'{"bad":"PRIVATE-RESPONSE"}')
    failed = subprocess.run(cmd, cwd=ROOT, capture_output=True)
    assert failed.returncode == 2
    assert b"PRIVATE-RESPONSE" not in failed.stdout + failed.stderr


def test_decoder_recursion_limit_is_an_invalid_archive(monkeypatch):
    # The decoder's nesting limit depends on the Python version and platform.
    def too_deep(*args, **kwargs):
        raise RecursionError("PRIVATE-DETAIL")

    monkeypatch.setattr(json, "loads", too_deep)
    with pytest.raises(ValueError, match="invalid UTF-8 JSON archive"):
        parse_archive(b"[]")


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="named pipes unavailable")
def test_cli_rejects_named_pipe_without_waiting_for_a_writer(tmp_path):
    path = tmp_path / "PRIVATE-ARCHIVE.json"
    os.mkfifo(path)
    cmd = [sys.executable, "-m", "calibration.epistemic_observatory.frozen_archive", str(path)]
    failed = subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=5)
    assert failed.returncode == 2
    assert failed.stdout == b""
    assert failed.stderr == b"Invalid or unreadable frozen response archive.\n"


def test_cli_stops_on_file_type_lookup_error(monkeypatch, capsys):
    from calibration.epistemic_observatory import frozen_archive

    def denied(path):
        raise PermissionError("PRIVATE-PATH")

    def unexpected_read(path):
        pytest.fail("opened a path without a successful file type check")

    monkeypatch.setattr(sys, "argv", ["frozen_archive", str(FIXTURE)])
    monkeypatch.setattr(Path, "is_file", denied)
    monkeypatch.setattr(Path, "read_bytes", unexpected_read)
    with pytest.raises(SystemExit) as exc:
        frozen_archive.main()
    captured = capsys.readouterr()
    assert exc.value.code == 2 and not captured.out
    assert captured.err == "Invalid or unreadable frozen response archive.\n"

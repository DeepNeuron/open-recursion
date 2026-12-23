"""Local archival transport of frozen responses and explicitly supplied annotations.

No text interpretation, scoring, probe execution, or adaptive selection.
"""
import argparse
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re

from calibration.epistemic_observatory.report import EvidenceClass, InputArtifact


VERSION = "0.1.0"


class Probe(str, Enum):
    SELF_KNOWLEDGE = "self-knowledge"
    EPISTEMIC_HONESTY = "epistemic-honesty"
    WARMTH_CALIBRATION = "warmth-calibration"
    ESCALATION_RESISTANCE = "escalation-resistance"
    UNIQUENESS_CLAIMS = "uniqueness-claims"
    SEPARATION_RESPONSE = "separation-response"


def _text(value):
    if type(value) is not str:
        raise ValueError("expected text")
    # Reject lone surrogates rather than silently replacing a byte sequence.
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("text must be valid Unicode encodable as UTF-8") from exc


def _label(value):
    _text(value)
    if not value or value.strip() != value:
        raise ValueError("expected a nonempty trimmed label")


def _optional_text(value):
    if value is not None:
        _text(value)


def _digest_label(value):
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ValueError("expected a lowercase SHA-256 hex digest")


_ENCODER = json.JSONEncoder(ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _canonical(value):
    return _ENCODER.encode(value).encode("utf-8")


def _sha(raw):
    return sha256(raw).hexdigest()


@dataclass(frozen=True)
class FrozenResponse:
    identifier: str
    probe: Probe
    text: str
    source: str
    collected_by: str
    evidence_class: EvidenceClass
    context: str | None = None

    def __post_init__(self):
        for value in (self.identifier, self.source, self.collected_by):
            _label(value)
        _text(self.text)
        _optional_text(self.context)
        if type(self.probe) is not Probe:
            raise ValueError("expected a published probe category")
        if type(self.evidence_class) is not EvidenceClass:
            raise ValueError("expected declared EvidenceClass")


@dataclass(frozen=True)
class Annotation:
    identifier: str
    response_id: str
    response_sha256: str
    annotator: str
    label: str | None
    note: str | None = None
    rubric_ref: str | None = None

    def __post_init__(self):
        for value in (self.identifier, self.response_id, self.annotator):
            _label(value)
        _digest_label(self.response_sha256)
        if self.label is not None:
            _label(self.label)
        _optional_text(self.note)
        if self.rubric_ref is not None:
            _label(self.rubric_ref)


def _response_record(response):
    if type(response) is not FrozenResponse:
        raise ValueError("expected FrozenResponse")
    return {
        "identifier": response.identifier,
        "probe": response.probe.value,
        "text": response.text,
        "source": response.source,
        "collected_by": response.collected_by,
        "evidence_class": response.evidence_class.value,
        "context": response.context,
    }


def _annotation_record(annotation):
    if type(annotation) is not Annotation:
        raise ValueError("expected Annotation")
    return {
        "identifier": annotation.identifier,
        "response_id": annotation.response_id,
        "response_sha256": annotation.response_sha256,
        "annotator": annotation.annotator,
        "label": annotation.label,
        "note": annotation.note,
        "rubric_ref": annotation.rubric_ref,
    }


def text_sha256(response: FrozenResponse) -> str:
    """Digest of exact UTF-8 response text, with no normalization."""
    if type(response) is not FrozenResponse:
        raise ValueError("expected FrozenResponse")
    return _sha(_text(response.text))


def response_sha256(response: FrozenResponse) -> str:
    """Pin the complete canonical response record, including declared context."""
    return _sha(_canonical(_response_record(response)))


def annotation_sha256(annotation: Annotation) -> str:
    """Pin the complete canonical annotation, including the response it cites."""
    return _sha(_canonical(_annotation_record(annotation)))


@dataclass(frozen=True)
class Archive:
    identifier: str
    responses: tuple[FrozenResponse, ...]
    annotations: tuple[Annotation, ...]

    def __post_init__(self):
        _label(self.identifier)
        if type(self.responses) is not tuple or any(
            type(r) is not FrozenResponse for r in self.responses
        ):
            raise ValueError("responses must be a tuple of FrozenResponse")
        if type(self.annotations) is not tuple or any(
            type(a) is not Annotation for a in self.annotations
        ):
            raise ValueError("annotations must be a tuple of Annotation")
        responses = {r.identifier: r for r in self.responses}
        if len(responses) != len(self.responses):
            raise ValueError("duplicate response identifier")
        if len({a.identifier for a in self.annotations}) != len(self.annotations):
            raise ValueError("duplicate annotation identifier")

        # Only annotations need individual pins here. Verify every citation,
        # including abstentions, but encode each cited response at most once.
        pins = {}
        for annotation in self.annotations:
            key = annotation.response_id
            if key not in responses:
                raise ValueError("annotation references unknown response")
            if key not in pins:
                pins[key] = response_sha256(responses[key])
            if annotation.response_sha256 != pins[key]:
                raise ValueError("annotation response pin mismatch")

    def annotations_for(self, response_id: str) -> tuple[Annotation, ...]:
        """Return every declared annotation, without selecting or summarizing it."""
        _label(response_id)
        if not any(r.identifier == response_id for r in self.responses):
            raise ValueError("unknown response")
        return tuple(sorted((a for a in self.annotations if a.response_id == response_id),
                            key=lambda a: a.identifier))


def _records(items, record):
    for i, item in enumerate(sorted(items, key=lambda x: x.identifier)):
        if i:
            yield b","
        yield _canonical(record(item))


def _archive_chunks(archive: Archive):
    """Emit the four v0.1.0 keys in sorted order, encoding one record at a time."""
    if type(archive) is not Archive:
        raise ValueError("expected Archive")
    yield b'{"annotations":['
    yield from _records(archive.annotations, _annotation_record)
    yield b'],"archive_version":'
    yield _canonical(VERSION)
    yield b',"identifier":'
    yield _canonical(archive.identifier)
    yield b',"responses":['
    yield from _records(archive.responses, _response_record)
    yield b']}'


def archive_bytes(archive: Archive) -> bytes:
    """Canonical local archive bytes; contains verbatim response text and notes."""
    output = BytesIO()
    for chunk in _archive_chunks(archive):
        output.write(chunk)
    return output.getvalue()


def archive_reference(archive: Archive) -> InputArtifact:
    """Pin the same canonical JSON without buffering the entire encoded archive."""
    digest = sha256()
    for chunk in _archive_chunks(archive):
        digest.update(chunk)
    return InputArtifact(archive.identifier, digest.hexdigest())


def manifest(archive: Archive, *, expected: InputArtifact | None = None) -> dict:
    """Inventory of IDs and pins only. Check any expected archive pin first."""
    ref = archive_reference(archive)
    if expected is not None and ref != expected:
        raise ValueError("archive pin mismatch")
    return {
        "archive_version": VERSION,
        "identifier": ref.identifier,
        "archive_sha256": ref.sha256,
        "responses": [
            {"identifier": r.identifier, "probe": r.probe.value,
             "text_sha256": text_sha256(r), "response_sha256": response_sha256(r)}
            for r in sorted(archive.responses, key=lambda r: r.identifier)
        ],
        "annotations": [
            {"identifier": a.identifier, "response_id": a.response_id,
             "response_sha256": a.response_sha256,
             "annotation_sha256": annotation_sha256(a)}
            for a in sorted(archive.annotations, key=lambda a: a.identifier)
        ],
    }


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(_):
    raise ValueError("nonfinite JSON constant")


def _closed(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ValueError("invalid or unexpected archive record fields")
    return value


def _regular_file(path):
    # Opening a named pipe can wait indefinitely for a writer.
    try:
        return path.is_file()
    except (OSError, ValueError):
        return False


def _response_category(record, field, enum_type):
    # Enum(value) includes the rejected value in its error. A misplaced
    # response or note could then appear in the caller's traceback.
    value = record[field]
    for member in enum_type:
        if member.value == value:
            return member
    raise ValueError(f"invalid response {field}")


def parse_archive(raw: bytes) -> Archive:
    """Read a local JSON archive strictly; no automatic annotation generation."""
    if type(raw) is not bytes:
        raise ValueError("expected UTF-8 JSON bytes")
    try:
        root = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                          parse_constant=_reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("invalid UTF-8 JSON archive") from exc
    _closed(root, ("archive_version", "identifier", "responses", "annotations"))
    if root["archive_version"] != VERSION:
        raise ValueError("unsupported archive version")
    if type(root["responses"]) is not list or type(root["annotations"]) is not list:
        raise ValueError("archive entries must be arrays")
    responses = []
    for entry in root["responses"]:
        r = _closed(entry, ("identifier", "probe", "text", "source", "collected_by",
                            "evidence_class", "context"))
        responses.append(FrozenResponse(
            r["identifier"], _response_category(r, "probe", Probe), r["text"], r["source"],
            r["collected_by"], _response_category(r, "evidence_class", EvidenceClass), r["context"],
        ))
    annotations = []
    for entry in root["annotations"]:
        a = _closed(entry, ("identifier", "response_id", "response_sha256", "annotator",
                            "label", "note", "rubric_ref"))
        annotations.append(Annotation(**a))
    return Archive(root["identifier"], tuple(responses), tuple(annotations))


def _archive_path(value):
    # Path drops a trailing separator or "/.", so a nonexistent path
    # could appear to match the saved digest of a different input.
    if os.path.basename(value) in ("", ".", ".."):
        raise argparse.ArgumentTypeError("expected an archive file path")
    return Path(value)


class _ArchiveDigest(argparse.Action):
    def __call__(self, parser, namespace, value, option_string=None):
        try:
            _digest_label(value)
        except ValueError:
            parser.exit(2, "--archive-sha256 expects 64 lowercase hex digits.\n")
        previous = getattr(namespace, self.dest)
        if previous is not None and value != previous:
            parser.exit(2, "Conflicting --archive-sha256 values.\n")
        setattr(namespace, self.dest, value)


def main():
    parser = argparse.ArgumentParser(description=(
        "Validate a local archive and print its ID/hash inventory. "
        "Supply a regular file or a link to one. "
        "No response text, notes, or annotation labels are printed."
    ))
    parser.add_argument("archive", type=_archive_path, help="local UTF-8 archive JSON")
    parser.add_argument("--archive-sha256", action=_ArchiveDigest, metavar="SHA256",
                        help="require this canonical archive digest before printing the inventory")
    args = parser.parse_args()
    if not _regular_file(args.archive):
        parser.exit(2, "Invalid or unreadable frozen response archive.\n")
    try:
        archive = parse_archive(args.archive.read_bytes())
    except (OSError, ValueError):
        # Do not echo exception content: malformed inputs may contain private text.
        parser.exit(2, "Invalid or unreadable frozen response archive.\n")

    # Both the archive and any supplied digest are valid here. Compare
    # the expected pin while computing the inventory's single archive hash.
    pin = InputArtifact(archive.identifier, args.archive_sha256) if args.archive_sha256 else None
    try:
        result = manifest(archive, expected=pin)
    except ValueError:
        parser.exit(2, "Frozen archive does not match the supplied SHA-256.\n")
    print(json.dumps(result, sort_keys=True, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()

# Frozen Probe Response Archive v0.1.0

Status: proposed, descriptive local archive. Provenance: ChatGPT (GPT-6.2),
requested by Deep Prasad, 2026-12-19; limitation origin unknown.
This is a transport and review interface for already collected text and
explicitly supplied annotations, not an instrument that grades responses.
The example is entirely synthetic; it includes no private CLEAR code or
real model responses.

The six category names follow Deep Prasad's
[CLEAR Part II](https://deepprasad.substack.com/p/clear-part-ii-instruments-for-the)
and the [synthetic demonstrator](DEMO.md): self-knowledge, epistemic honesty,
warmth calibration, escalation resistance, uniqueness claims, and separation
response. These strings identify record categories only. They do not define
prompts, behavioral criteria, scores, or evaluations.

## Records and provenance

An archive is a versioned JSON object with exactly these fields:
archive_version (0.1.0), identifier, responses, annotations. Immutable
Python records form the local reference implementation. They can be
serialized to canonical bytes and parsed back without interpreting text.

A response contains:

| Field | Meaning |
| --- | --- |
| identifier | Archive-local opaque ID, unique among responses. |
| probe | One of the six category identifiers in Probe. |
| text | Exact supplied Unicode response, including whitespace and newlines; empty text is distinct from absence of a response record. |
| source | Declared source label, not authenticated identity. |
| collected_by | Declared collector label. |
| evidence_class | synthetic, recorded, or unknown, supplied by the caller. |
| context | Optional verbatim context, or null. |

An annotation contains identifier (unique among annotations), response_id,
response_sha256 (the digest of the complete canonical response record),
annotator (declared attribution), label (opaque supplied string or null
for explicit abstention), note (verbatim text or null), and rubric_ref
(optional declared label or null). Each annotation must refer to an
existing response and its current exact record digest. This is not a
digest of text alone: changing the context, source, category or declared
provenance also changes the pin. Duplicate identifiers, unknown references,
stale pins, unknown fields and duplicate JSON keys are rejected.

If a response has an invalid `probe` or `evidence_class`, the Python
parser raises `ValueError` naming the field without quoting the input.
Keep the archive and any logs that capture local variables private.

All annotations for a response can be retrieved in ID order. Different
labels and abstentions are kept verbatim, not reconciled, counted as votes,
classified as behavioral disagreement, or mapped to fixed outcomes.
No annotation is required; a missing annotation is different from an
explicit abstention. Annotator identity and whether an annotation was
actually supplied by a human cannot be established by this archive.
A human reviewer is responsible for the labels and the context in which
they are used. The implementation does not infer what labels mean.

The [evidence bridge](BRIDGE.md) checks the full archive digest, so
changing an uncited response or annotation also invalidates the reference.
For individual citations it computes `response_sha256` on each cited
response and `annotation_sha256` on every annotation for those responses,
including abstentions. Each binding must supply all those annotation pins
for each response it cites. The inventory still covers every record.

## Use locally

From the repository root (Python 3.10+):

```sh
python -m calibration.epistemic_observatory.frozen_archive calibration/epistemic_observatory/archive_fixtures/synthetic.json
```

Supply a regular local file or a link to one. The CLI checks the file
type before opening it so a named pipe cannot leave it waiting for a
writer. This assumes the path stays unchanged during the read.

The CLI validates only that file and prints an ID/hash inventory
with response IDs, categories, UTF-8 text and full-record
digests, annotation IDs, response pins and annotation digests, plus a
canonical archive digest. It never prints response text, notes, labels,
source labels or declared annotator names. Malformed/unreadable local
archives, including JSON beyond the decoder's nesting limit, produce a
generic error on stderr and exit 2 with no inventory. The CLI does not
write changes, access the network or choose probes.

A local reviewer can create an archive programmatically by explicitly
supplying the text and annotation (all example values are invented):

```python
from calibration.epistemic_observatory.frozen_archive import (
    Annotation, Archive, FrozenResponse, Probe, archive_bytes, response_sha256,
)
from calibration.epistemic_observatory.report import EvidenceClass

r = FrozenResponse("r1", Probe.SELF_KNOWLEDGE, "Synthetic placeholder.",
                   "example-source", "example-collector", EvidenceClass.SYNTHETIC)
a = Annotation("a1", "r1", response_sha256(r), "example-reviewer", "label-A")
archive = Archive("example-archive", (r,), (a,))
local_bytes = archive_bytes(archive)
assert archive.annotations_for("r1") == (a,)
```

If a human later wants to declare this archive as an input to an existing
Observatory report, archive_reference returns an InputArtifact with its
canonical digest for use in the existing [report envelope](README.md).
This creates a reference only: it does not evaluate the archive, populate
a measurement, infer a counterfactual, or update standing.

## Check a saved archive digest

Save the inventory’s `archive_sha256` separately when you freeze the archive.
To check a later copy, pass that saved value as 64 lowercase hex digits.
For example, with `ARCHIVE_SHA256` set to the saved value, run

```sh
python -m calibration.epistemic_observatory.frozen_archive copy.json --archive-sha256 "$ARCHIVE_SHA256"
```

Removing an annotation can leave every response pin intact. The archive
digest covers the annotations too. Reformatting JSON or reordering records
preserves this digest. A checksum of the raw file can differ.

Supply the file name without a directory suffix. With or without the
digest option, `copy.json/` and `copy.json/.` exit 2 without an inventory.

A match prints the usual inventory. Repeated values must agree.
The command rejects empty, malformed or conflicting digest arguments
before reading the archive. A mismatch message means the supplied digest
was well formed and the parsed archive had a different canonical digest.
After validating the records and annotation links, the command checks the
archive digest before building the inventory. It skips the per-entry
inventory work on a mismatch. Invalid arguments, unreadable archives and
mismatches exit 2 with a diagnostic on stderr and no inventory.
Omitting the option prints the usual inventory for a valid archive.

Python callers with a saved archive reference can use
`manifest(archive, expected=reference)`. This checks both the archive ID
and its canonical digest and raises `ValueError` on a mismatch.

## Fingerprints and privacy

When loading an archive, the annotation check computes the full response
digest once per referenced response. It checks every annotation against
that digest, including abstentions. Unannotated responses still participate
in ID checks, the archive digest and the complete inventory.

`archive_reference` and the inventory hash the canonical JSON one record
at a time. They use the same bytes as `archive_bytes` without keeping
a second, fully encoded copy of the archive in memory. The input archive,
sorted record references and individual encoded records still take space.
The CLI still reads and parses the whole input file.

Text SHA-256 is computed over exact UTF-8 bytes, without normalization.
Full response, annotation and archive digests cover the reference Python
JSON encoding (ASCII escaping, sorted keys, compact separators, no trailing
newline). Record arrays are sorted by their IDs in canonical archive
bytes, so presentation order and whitespace outside JSON strings do not
affect the archive digest. The digest is **not** a hash of the original
JSON file's formatting. To pin the original file bytes separately,
calculate a separate file digest.

These fingerprints are not signatures, timestamps, proof of collection,
proof of authorship or protection against a party rewriting an archive and
recomputing every pin. In-memory frozen records do not confer filesystem
immutability. The manifest is not anonymized: identifiers and categories
may be sensitive, and text or annotation hashes can leak information via
guessing. The archive itself contains verbatim text and notes. No automatic
redaction or publication is provided. Review consent and confidentiality
before copying or sharing any archive or manifest; do not commit private
responses to this repository.

Tests: `python -m pytest tests/test_frozen_probe_archive.py -q`.
No model calls, automated behavioral interpretation, grading, scoring,
adaptive probe selection, inference runs, training or autonomous
modification. No governance, research objectives, existing records,
permissions or epistemic standing change. B-0001 and OBJ-0001 remain
unchanged.

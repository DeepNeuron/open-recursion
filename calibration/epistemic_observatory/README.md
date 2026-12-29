# Open Epistemic Observatory v0.1.0 — reporting specification

Status: proposed, descriptive, non-binding. Provenance: ChatGPT (GPT-6.2),
requested by Deep Prasad, 2026-12-18; limitation origin unknown.

The Observatory is an offline interoperability convention for existing
measurements, not an observatory service. It adds no measurement
algorithms, model integration, network access, telemetry collection,
automated evaluation loop, deployment gate, certification, ranking,
participant standing, or operational authority. It does not modify existing
research plans or governance. B-0001 and OBJ-0001 remain unchanged.

## Instrument registry

| Instrument ID | Version | Payload owner |
| --- | --- | --- |
| epistemic-circularity | 0.1 | [Circularity audit](../epistemic_circularity/README.md) |
| boundary-retention | 0.1 | [Temporal retention](../temporal_metrology/README.md) |
| motif-persistence | 0.1 | [Temporal declared motifs](../temporal_metrology/README.md) |
| counterfactual-coherence | 0.1 | [Counterfactual comparison](../counterfactual_coherence/README.md) |
| epistemic-yield | 0.1 (experimental) | [Epistemic Yield per Dollar](EPISTEMIC_YIELD.md) |

The first four payload types are returned by the three original instruments.
The fifth is an optional experimental, independently human-annotated resource
metrology report; it does not change the original four.
The reference adapter does not invoke any of them. A human calls the instrument
separately, supplies declared provenance and exports the result. It neither
discovers nor schedules measurements. No composite score is defined.
Measurements from different instruments or sample populations are not
interchangeable.

## Common report envelope

The companion [JSON Schema](report.schema.json) uses Draft 2020-12 and
describes the envelope and exact top-level payload member names. The
instrument-version documentation and Python report types define the nested
payload semantics. This schema intentionally does not validate every nested
payload value, relationships among counts, provenance truth, or whether a
report was actually computed. Passing schema validation alone does not
constitute a valid result or reproduction. The reference adapter is for
typed instrument outputs, not arbitrary imported JSON.

| Member | Meaning |
| --- | --- |
| schema_version | Constant 0.1.0. Reject unsupported envelope versions. |
| scope | Constant descriptive-offline. No permission or finding follows. |
| instrument | Exact registered ID and instrument version. |
| provenance | Declared author, optional model version, evidence class (synthetic, recorded, unknown), optional 40-digit Git revision, limitation origin, ordered artifact declarations. |
| limitations | Common and instrument-specific interpretation limits; retained verbatim. |
| payload | Complete versioned instrument report, without reweighting, dropping unknowns, or combining outcomes. |

Input artifacts carry a caller-declared identifier and SHA-256 digest or null.
A null digest or empty artifact list is permitted and discloses incomplete
artifact provenance; the adapter does not open files or verify hashes.
Input artifact IDs must be unique in the typed adapter and sorted by ID
in its output. A recorded evidence-class declaration says nothing about
independent verification. The reference adapter does not verify revision
existence, authorship, completeness, permission to disclose, or actual use
of an input. An artifact ID is an opaque label, never a path to open.

## Encoding

The reference Python implementation encodes only registered report
dataclasses, their declared nested record types, supported enum values,
tuples as arrays, JSON primitives, and exact fractions as objects
with integer numerator and positive denominator. Fractions preserve their
exact value; floating-point retention estimates retain the original finite
Python float and are not exact fractions. Undefined metrics and missing
observations remain JSON null; zero, false and null are not interchangeable.
Nonfinite numbers and unsupported field types are rejected. The adapter
does not certify that a manually constructed typed report was computed
correctly. Its output includes all of the report fields, not a partial score.

Use Unicode scalar values in provenance and payload strings. The Python
adapter rejects surrogate code points, including adjacent high and low
surrogates. A JSON reader can combine them into one character and make
two distinct identifiers appear identical. Supplementary characters such
as U+1F680 are valid. The adapter preserves spelling without normalization.

Reference bytes: Python json.dumps with ASCII escaping, sorted keys,
compact separators, no NaN/infinity, UTF-8, and no trailing newline. This
gives reproducible bytes for the same encoded values and declared metadata
in the reference implementation. It is not a general cross-language JSON
canonicalization standard; floating-point representations may require
explicit interoperability testing. SHA-256 of these bytes is a detached
content fingerprint, not a signature, timestamp, evidence verification
or authorization. A metadata or payload change changes the fingerprint
except for a cryptographic collision. No hash is embedded in the bytes it
hashes.

Unsupported envelope or instrument versions must not be interpreted as
known versions. Epistemic Yield also records its instrument version in
`payload.version`. The Python exporter and JSON Schema require the string
`"0.1"` there, matching `instrument.version`. The envelope has its own
`schema_version` of `"0.1.0"`.

An incompatible envelope or payload change requires a new
version and independently reviewed specification. Existing report values
must not be silently reinterpreted.

## Synthetic usage

From repository root, Python 3.10+:

```python
from calibration.temporal_metrology.temporal import measure_retention
from calibration.epistemic_observatory.report import (
    EvidenceClass, Provenance, canonical_bytes, report_sha256,
)
r = measure_retention(tuple("00110"), lag=1)
p = Provenance("example", EvidenceClass.SYNTHETIC, None, ())
print(canonical_bytes(r, p).decode("utf-8"))
print(report_sha256(r, p))
```

Run `python -m pytest tests/test_epistemic_observatory.py -q`. Synthetic
tests validate all four report types, preserving missing values, conflicts,
raw counts, exact fractions and the reference byte fingerprint.

## Publication and governance boundary

Reports may contain claim labels, source identifiers and other supplied
information. The adapter is local, performs no redaction, and never
publishes anything. Humans review consent, confidentiality, provenance and
the complete payload before any sharing. A fingerprint is not anonymization,
and pseudonymous IDs may still be identifying.

A transport report is not a governed result or verification record. Any
future empirical study must follow the repository's separate
preregistration, result and independent review procedures. No report or
digest can directly update epistemic standing or grant operational
permissions. This proposal is deliberately not a live Observatory,
leaderboard, incentive mechanism or autonomous research workflow.

## End-to-end synthetic demonstration

See [the offline demonstrator](DEMO.md) for a fixed synthetic fixture,
four instrument types, explicit null and periodic controls, and a static
checkpoint referencing the exported report fingerprints.

## Frozen response archival

The [local frozen probe response archive](FROZEN_ARCHIVE.md) preserves
already collected text, explicitly supplied annotations and content pins.
It creates a declared artifact reference for the report envelope without
automatically interpreting or evaluating any response.

## Human-reviewed evidence bridge

The [offline evidence bridge](BRIDGE.md) binds explicitly declared instrument
inputs to frozen archive records and retains separate human interpretation
and report reviews. It does not infer inputs from response text.

"""Common, offline transport for existing descriptive instrument reports."""
from dataclasses import dataclass, fields
from enum import Enum
from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite
import re

from calibration.epistemic_circularity import circularity as circ
from calibration.temporal_metrology import temporal
from calibration.counterfactual_coherence import coherence as cf
from calibration.epistemic_observatory import epistemic_yield as eyd


SCHEMA_VERSION = "0.1.0"
INSTRUMENT_VERSION = "0.1"
COMMON_LIMITATIONS = (
    "Declared provenance and artifact identifiers are not verified.",
    "This descriptive report does not establish truth, standing or authority.",
)
_INSTRUMENTS = {
    eyd.Audit: ("epistemic-yield", (
        "Provisional human-assessed measures, not knowledge or utility guarantees.",
        "Reviewer-specific frontier membership is descriptive, not a ranking or recommendation.",
    )),
    circ.Audit: ("epistemic-circularity", (
        "Declared dependency topology is not semantic correctness or source independence.",
    )),
    temporal.Retention: ("boundary-retention", (
        "Retention does not establish memory, causality or consciousness.",
        "Uncertainty is not estimated; incomplete and overlapping samples can mislead.",
    )),
    temporal.MotifPersistence: ("motif-persistence", (
        "Declared motif presence is not proof of closure or continuous survival.",
        "Uncertainty is not estimated; unknown slots are not observed absences.",
    )),
    cf.Audit: ("counterfactual-coherence", (
        "Matching a declared expectation does not establish truth or causal isolation.",
        "Outcome counts are not independent trials or an aggregate coherence score.",
    )),
}
_RECORD_TYPES = frozenset((
    circ.Audit, circ.Edge, circ.Ancestry, circ.Cycle, circ.SharedAncestry,
    temporal.Retention, temporal.MotifPersistence,
    cf.Audit, cf.Comparison, cf.Expectation, cf.Endpoint, cf.Observation,
    eyd.Audit, eyd.Experiment, eyd.Arm, eyd.Protocol, eyd.Expenditure,
    eyd.Evidence, eyd.Annotation, eyd.EvidenceAnnotation, eyd.Ratio,
    eyd.RetrievalMeasurement, eyd.ReviewerMeasurement, eyd.Comparison, eyd.Frontier,
))
_ENUM_TYPES = frozenset((circ.Relation, cf.Relation, cf.EndpointStatus, cf.Outcome, eyd.Finding))


def _check_text(value):
    # JSON readers can combine two surrogate code points into one character,
    # making distinct Python identifiers or observation values look identical.
    if re.search(r"[\ud800-\udfff]", value):
        raise ValueError("report text cannot contain surrogate code points")


def _label(value):
    if type(value) is not str or not value or value.strip() != value:
        raise ValueError("expected a nonempty trimmed string")
    _check_text(value)


def _optional_hex(value, length):
    if value is not None and (
        type(value) is not str or re.fullmatch(r"[0-9a-f]{" + str(length) + "}", value) is None
    ):
        raise ValueError(f"expected a lowercase {length}-digit hex string or None")


class EvidenceClass(str, Enum):
    SYNTHETIC = "synthetic"
    RECORDED = "recorded"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class InputArtifact:
    identifier: str
    sha256: str | None

    def __post_init__(self):
        _label(self.identifier)
        _optional_hex(self.sha256, 64)


_RECORD_TYPES = _RECORD_TYPES | {InputArtifact}


@dataclass(frozen=True)
class Provenance:
    author: str
    evidence_class: EvidenceClass
    code_revision: str | None
    input_artifacts: tuple[InputArtifact, ...]
    model_version: str | None = None
    limitation_origin: str = "unknown"

    def __post_init__(self):
        _label(self.author)
        _label(self.limitation_origin)
        if self.model_version is not None:
            _label(self.model_version)
        if type(self.evidence_class) is not EvidenceClass:
            raise ValueError("expected EvidenceClass")
        _optional_hex(self.code_revision, 40)
        if type(self.input_artifacts) is not tuple or any(
            type(x) is not InputArtifact for x in self.input_artifacts
        ):
            raise ValueError("expected tuple of InputArtifact")
        if len({x.identifier for x in self.input_artifacts}) != len(self.input_artifacts):
            raise ValueError("duplicate input artifact identifier")


def _json_value(value):
    """Encode only explicitly supported report field types."""
    if type(value) is str:
        _check_text(value)
        return value
    if value is None or type(value) in (bool, int):
        return value
    if type(value) is float:
        if not isfinite(value):
            raise ValueError("nonfinite report number")
        return value
    if type(value) is Fraction:
        return {"numerator": value.numerator, "denominator": value.denominator}
    if type(value) in _ENUM_TYPES:
        return value.value
    if type(value) is tuple:
        return [_json_value(item) for item in value]
    if type(value) in _RECORD_TYPES:
        return {field.name: _json_value(getattr(value, field.name)) for field in fields(value)}
    raise ValueError(f"unsupported report field type: {type(value).__name__}")


def envelope(report, provenance: Provenance) -> dict:
    """Return the explicit report envelope; not a verification of its contents."""
    if type(provenance) is not Provenance:
        raise ValueError("expected Provenance")
    if type(report) not in _INSTRUMENTS:
        raise ValueError("unsupported instrument report")
    if type(report) is eyd.Audit and (
        type(report.version) is not str or report.version != INSTRUMENT_VERSION
    ):
        raise ValueError("unsupported epistemic-yield payload version")
    instrument, limitations = _INSTRUMENTS[type(report)]
    return {
        "schema_version": SCHEMA_VERSION,
        "scope": "descriptive-offline",
        "instrument": {"id": instrument, "version": INSTRUMENT_VERSION},
        "provenance": {
            "author": provenance.author,
            "model_version": provenance.model_version,
            "evidence_class": provenance.evidence_class.value,
            "code_revision": provenance.code_revision,
            "limitation_origin": provenance.limitation_origin,
            "input_artifacts": [
                {"identifier": x.identifier, "sha256": x.sha256}
                for x in sorted(provenance.input_artifacts, key=lambda x: x.identifier)
            ],
        },
        "limitations": list(COMMON_LIMITATIONS + limitations),
        "payload": _json_value(report),
    }


def canonical_bytes(report, provenance: Provenance) -> bytes:
    """Version 0.1.0 reference Python encoding, not a cross-language standard."""
    return json.dumps(
        envelope(report, provenance), sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False,
    ).encode("utf-8")


def report_sha256(report, provenance: Provenance) -> str:
    """Detached digest of reference bytes, not a signature or evidence check."""
    return sha256(canonical_bytes(report, provenance)).hexdigest()

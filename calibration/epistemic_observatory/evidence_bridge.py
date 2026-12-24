"""Explicit, offline interpretation of archived observations; no text grading."""
from collections import defaultdict
from dataclasses import asdict, dataclass
from enum import Enum
from hashlib import sha256
import json
import re

from calibration.epistemic_circularity import circularity as circ
from calibration.temporal_metrology import temporal
from calibration.counterfactual_coherence import coherence as cf
from calibration.epistemic_observatory import frozen_archive
from calibration.epistemic_observatory.frozen_archive import (
    Archive, archive_reference, manifest as manifest,
)
from calibration.epistemic_observatory.report import (
    EvidenceClass, InputArtifact, Provenance, _check_text, canonical_bytes,
)

VERSION = "0.1.0"


def _label(s):
    if type(s) is not str or not s.strip() or s.strip() != s:
        raise ValueError("expected nonempty trimmed label")
    s.encode("utf-8")


def _pin(s):
    if type(s) is not str or re.fullmatch("[0-9a-f]{64}", s) is None:
        raise ValueError("expected SHA-256")


def _bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


@dataclass(frozen=True)
class EvidencePin:
    response_id: str
    response_sha256: str
    annotation_id: str | None = None
    annotation_sha256: str | None = None

    def __post_init__(self):
        _label(self.response_id)
        _pin(self.response_sha256)
        if (self.annotation_id is None) != (self.annotation_sha256 is None):
            raise ValueError("annotation ID and pin must appear together")
        if self.annotation_id is not None:
            _label(self.annotation_id)
            _pin(self.annotation_sha256)


@dataclass(frozen=True)
class Binding:
    target: str
    rationale: str
    evidence: tuple[EvidencePin, ...]

    def __post_init__(self):
        _label(self.target)
        _label(self.rationale)
        if type(self.evidence) is not tuple or any(type(p) is not EvidencePin for p in self.evidence):
            raise ValueError("expected immutable evidence pins")
        if len(set(self.evidence)) != len(self.evidence):
            raise ValueError("duplicate evidence pin")


@dataclass(frozen=True)
class CircularityInput:
    graph: circ.Graph


@dataclass(frozen=True)
class RetentionInput:
    states: tuple[str | None, ...]
    lag: int


@dataclass(frozen=True)
class MotifInput:
    snapshots: tuple[circ.Graph | None, ...]
    cycle: tuple[str, ...]
    lag: int


@dataclass(frozen=True)
class CounterfactualInput:
    plan: cf.Plan
    snapshots: tuple[cf.Snapshot, ...]


INPUTS = (CircularityInput, RetentionInput, MotifInput, CounterfactualInput)


def _targets(spec):
    """Every observed element needs a link; design choices and missing slots do not."""
    targets = {}

    def graph(g, prefix):
        if type(g) is not circ.Graph:
            raise ValueError("expected Graph")
        for i, _ in enumerate(g.nodes):
            targets[f"{prefix}/nodes/{i}"] = True
        for i, _ in enumerate(g.edges):
            targets[f"{prefix}/edges/{i}"] = True

    if type(spec) is CircularityInput:
        graph(spec.graph, "graph")
    elif type(spec) is RetentionInput:
        temporal.validate_retention_input(spec.states, spec.lag)
        targets["lag"] = False
        targets.update({f"states/{i}": v is not None for i, v in enumerate(spec.states)})
    elif type(spec) is MotifInput:
        temporal.validate_motif_input(spec.snapshots, spec.cycle, spec.lag)
        targets.update({"cycle": False, "lag": False})
        for i, g in enumerate(spec.snapshots):
            targets[f"snapshots/{i}"] = g is not None
            if g is not None:
                graph(g, f"snapshots/{i}")
    elif type(spec) is CounterfactualInput:
        cf.validate_inputs(spec.plan, spec.snapshots)
        for i, _ in enumerate(spec.plan.expectations):
            targets[f"expectations/{i}"] = False
        for i, s in enumerate(spec.snapshots):
            targets[f"snapshots/{i}"] = True
            for j, _ in enumerate(s.observations):
                targets[f"snapshots/{i}/observations/{j}"] = True
    else:
        raise ValueError("unregistered input type")
    return targets


@dataclass(frozen=True)
class Interpretation:
    identifier: str
    archive: InputArtifact
    author: str
    rationale: str
    limitations: str
    spec: CircularityInput | RetentionInput | MotifInput | CounterfactualInput
    bindings: tuple[Binding, ...]

    @property
    def _review_identifier(self):
        return self.identifier + "-reviews"

    def __post_init__(self):
        for value in (self.identifier, self.author, self.rationale, self.limitations):
            _label(value)
        if type(self.archive) is not InputArtifact or self.archive.sha256 is None:
            raise ValueError("archive must be pinned")
        # Report provenance requires three distinct IDs. Renaming the
        # interpretation after review would change the digest reviewers saw.
        if self.archive.identifier in (self.identifier, self._review_identifier):
            raise ValueError("archive identifier conflicts with the interpretation or its reviews")
        if type(self.bindings) is not tuple or any(type(x) is not Binding for x in self.bindings):
            raise ValueError("expected immutable bindings")
        targets = _targets(self.spec)
        if len({b.target for b in self.bindings}) != len(self.bindings):
            raise ValueError("duplicate binding target")
        if set(targets) != {b.target for b in self.bindings}:
            raise ValueError("binding coverage mismatch")
        for b in self.bindings:
            if targets[b.target] and not b.evidence:
                raise ValueError("observed input needs evidence")


def _check_spec_text(value):
    # asdict converts nested records to dictionaries and preserves tuples.
    if isinstance(value, str):
        _check_text(value)
    elif isinstance(value, dict):
        for item in value.values():
            _check_spec_text(item)
    elif isinstance(value, tuple):
        for item in value:
            _check_spec_text(item)


def interpretation_bytes(plan):
    if type(plan) is not Interpretation:
        raise ValueError("expected Interpretation")
    record = asdict(plan)
    _check_spec_text(record["spec"])
    return _bytes({"version": VERSION, "instrument": type(plan.spec).__name__, **record})


def interpretation_reference(plan):
    return InputArtifact(plan.identifier, sha256(interpretation_bytes(plan)).hexdigest())


def validate_bindings(archive, plan):
    if type(archive) is not Archive or type(plan) is not Interpretation:
        raise ValueError("expected Archive and Interpretation")
    if archive_reference(archive) != plan.archive:
        raise ValueError("archive pin mismatch")

    # The archive pin covers every record. Individual pins are only needed
    # for cited responses and *all* their annotations, even omitted ones.
    cited = {p.response_id for b in plan.bindings for p in b.evidence}
    responses = {r.identifier: frozen_archive.response_sha256(r)
                 for r in archive.responses if r.identifier in cited}
    annotations = defaultdict(dict)
    for a in archive.annotations:
        if a.response_id in cited:
            annotations[a.response_id][a.identifier] = frozen_archive.annotation_sha256(a)

    for b in plan.bindings:
        supplied = {}
        for p in b.evidence:
            if responses.get(p.response_id) != p.response_sha256:
                raise ValueError("unknown or stale response pin")
            # A bare response pin still requires coverage of any archived annotations.
            ids = supplied.setdefault(p.response_id, set())
            if p.annotation_id is not None:
                if annotations[p.response_id].get(p.annotation_id) != p.annotation_sha256:
                    raise ValueError("unknown, stale or mismatched annotation pin")
                ids.add(p.annotation_id)
        for response_id, ids in supplied.items():
            if ids != annotations[response_id].keys():
                raise ValueError("binding omits archived annotations")


class Disposition(str, Enum):
    ACCEPT = "accept"
    DISPUTE = "dispute"
    UNRESOLVED = "unresolved"


@dataclass(frozen=True)
class Review:
    reviewer: str
    target_sha256: str
    disposition: Disposition
    rationale: str

    def __post_init__(self):
        _label(self.reviewer)
        _label(self.rationale)
        _pin(self.target_sha256)
        if type(self.disposition) is not Disposition:
            raise ValueError("expected declared disposition")


def _check_review_tuple(reviews):
    if type(reviews) is not tuple or any(type(r) is not Review for r in reviews):
        raise ValueError("expected immutable review declarations")


def review_bytes(reviews: tuple[Review, ...]) -> bytes:
    """Encode the ordered declarations, including reviewer IDs and verbatim rationales.

    This preserves the input. It does not check targets or confer acceptance.
    """
    _check_review_tuple(reviews)
    return _bytes([asdict(r) for r in reviews])


@dataclass(frozen=True)
class Measurement:
    interpretation: InputArtifact
    archive: InputArtifact
    reviews: tuple[Review, ...]
    report_bytes: bytes | None

    @property
    def report_sha256(self):
        return None if self.report_bytes is None else sha256(self.report_bytes).hexdigest()


def measure(archive, plan, reviews):
    """Explicit one-plan call; disputed or unreviewed inputs produce no report."""
    validate_bindings(archive, plan)
    ref = interpretation_reference(plan)
    _check_review_tuple(reviews)
    if len({r.reviewer for r in reviews}) != len(reviews):
        raise ValueError("duplicate review identity")
    if any(r.target_sha256 != ref.sha256 or r.reviewer == plan.author for r in reviews):
        raise ValueError("stale review or self-review")
    if not reviews or any(r.disposition is not Disposition.ACCEPT for r in reviews):
        return Measurement(ref, plan.archive, reviews, None)
    spec = plan.spec
    if type(spec) is CircularityInput:
        report = circ.analyze(spec.graph)
    elif type(spec) is RetentionInput:
        report = temporal.measure_retention(spec.states, spec.lag)
    elif type(spec) is MotifInput:
        report = temporal.measure_motif(spec.snapshots, spec.cycle, spec.lag)
    else:
        report = cf.audit(spec.plan, spec.snapshots)
    review_ref = InputArtifact(plan._review_identifier, sha256(review_bytes(reviews)).hexdigest())
    evidence_class = EvidenceClass.SYNTHETIC if archive.responses and all(
        r.evidence_class is EvidenceClass.SYNTHETIC for r in archive.responses
    ) else EvidenceClass.UNKNOWN
    provenance = Provenance(plan.author, evidence_class, None, (plan.archive, ref, review_ref))
    return Measurement(ref, plan.archive, reviews, canonical_bytes(report, provenance))


def attach_report_reviews(measurement, reviews):
    """Retain declared post-measurement reviews; never ratify or assign standing."""
    if type(measurement) is not Measurement or measurement.report_bytes is None:
        raise ValueError("no report to review")
    if type(reviews) is not tuple or any(type(r) is not Review for r in reviews):
        raise ValueError("expected immutable review declarations")
    target = measurement.report_sha256
    if any(r.target_sha256 != target for r in reviews):
        raise ValueError("stale report review")
    if len({r.reviewer for r in reviews}) != len(reviews):
        raise ValueError("duplicate report review identity")
    return measurement, reviews

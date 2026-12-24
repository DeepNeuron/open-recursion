"""Experimental, human-assessed resource-normalized metrology, offline only."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from calibration.epistemic_observatory.report import InputArtifact

VERSION = "0.1"


def _label(value):
    if type(value) is not str or not value or value.strip() != value:
        raise ValueError("expected nonempty trimmed label")
    value.encode("utf-8")


def _artifact(value):
    from calibration.epistemic_observatory.report import InputArtifact
    if type(value) is not InputArtifact or value.sha256 is None:
        raise ValueError("expected pinned artifact")


def _fraction(value, minimum=None, maximum=None):
    if value is not None and (type(value) is not Fraction
                              or (minimum is not None and value < minimum)
                              or (maximum is not None and value > maximum)):
        raise ValueError("expected exact Fraction in declared range or None")


def _tuple(value, item_type):
    if type(value) is not tuple or any(type(item) is not item_type for item in value):
        raise ValueError("expected immutable tuple of " + item_type.__name__)


@dataclass(frozen=True)
class Protocol:
    """Pinned, human-written rubric, common experimental conditions and pricing basis."""
    rubric: InputArtifact
    conditions: InputArtifact
    pricing: InputArtifact
    quality_unit: str
    contribution_unit: str

    def __post_init__(self):
        for pin in (self.rubric, self.conditions, self.pricing):
            _artifact(pin)
        _label(self.quality_unit)
        _label(self.contribution_unit)


@dataclass(frozen=True)
class Expenditure:
    currency: str
    retrieval: Fraction | None
    total: Fraction | None
    ledger: InputArtifact

    def __post_init__(self):
        if type(self.currency) is not str or not re.fullmatch("[A-Z]{3}", self.currency):
            raise ValueError("expected three-letter currency code")
        _fraction(self.retrieval, 0)
        _fraction(self.total, 0)
        if self.total is not None and self.retrieval is not None and self.retrieval > self.total:
            raise ValueError("retrieval exceeds total")
        _artifact(self.ledger)


@dataclass(frozen=True)
class Evidence:
    """Order in Arm.evidence defines the marginal contribution context."""
    artifact: InputArtifact
    source: InputArtifact

    def __post_init__(self):
        _artifact(self.artifact)
        _artifact(self.source)


@dataclass(frozen=True)
class Arm:
    identifier: str
    response: InputArtifact
    protocol: Protocol
    cost: Expenditure
    evidence: tuple[Evidence, ...]
    collected_by: str

    def __post_init__(self):
        _label(self.identifier)
        _label(self.collected_by)
        _artifact(self.response)
        if type(self.protocol) is not Protocol or type(self.cost) is not Expenditure:
            raise ValueError("expected protocol and expenditure")
        _tuple(self.evidence, Evidence)
        if len({e.artifact.identifier for e in self.evidence}) != len(self.evidence):
            raise ValueError("duplicate evidence identifier")


def arm_reference(arm):
    """Pin all arm metadata including ordered evidence and resource ledger."""
    from calibration.epistemic_observatory.report import InputArtifact, _json_value
    if type(arm) is not Arm:
        raise ValueError("expected Arm")
    raw = json.dumps({"version": VERSION, "arm": _json_value(arm)},
                     sort_keys=True, ensure_ascii=True, separators=(",", ":"),
                     allow_nan=False).encode("utf-8")
    return InputArtifact(arm.identifier, sha256(raw).hexdigest())


class Finding(str, Enum):
    YES = "yes"
    NO = "no"
    UNCERTAIN = "uncertain"
    NOT_APPLICABLE = "not-applicable"


@dataclass(frozen=True)
class EvidenceAnnotation:
    evidence: InputArtifact
    relevance: Fraction | None
    contribution: Fraction | None
    attribution: Finding | None
    entailment: Finding | None
    correctness: Finding | None
    novelty: Finding | None
    redundancy: Finding | None
    contradiction: Finding | None
    uncertainty_reduction: Finding | None
    rationale: str
    verification: InputArtifact

    def __post_init__(self):
        _artifact(self.evidence)
        _artifact(self.verification)
        _label(self.rationale)
        _fraction(self.relevance, 0, 1)
        _fraction(self.contribution)
        if any(value is not None and type(value) is not Finding
               for value in self.dimensions):
            raise ValueError("expected explicit Finding or None")

    @property
    def dimensions(self):
        return (self.attribution, self.entailment, self.correctness, self.novelty,
                self.redundancy, self.contradiction, self.uncertainty_reduction)

    @property
    def complete(self):
        return self.relevance is not None and self.contribution is not None and all(
            value is not None for value in self.dimensions)


@dataclass(frozen=True)
class Annotation:
    """One declared independent human's review of the exact frozen arm."""
    reviewer: str
    arm: InputArtifact
    independently_reviewed: bool
    quality: Fraction | None
    quality_rationale: str
    quality_verification: InputArtifact
    evidence: tuple[EvidenceAnnotation, ...]

    def __post_init__(self):
        _label(self.reviewer)
        _artifact(self.arm)
        _artifact(self.quality_verification)
        _label(self.quality_rationale)
        if type(self.independently_reviewed) is not bool:
            raise ValueError("independence declaration must be boolean")
        _fraction(self.quality)
        _tuple(self.evidence, EvidenceAnnotation)
        if len({a.evidence.identifier for a in self.evidence}) != len(self.evidence):
            raise ValueError("duplicate evidence annotation")


@dataclass(frozen=True)
class Experiment:
    baseline: Arm
    augmented: tuple[Arm, ...]
    reviewers: tuple[str, ...]
    annotations: tuple[Annotation, ...]
    provenance: tuple[InputArtifact, ...] = ()

    def __post_init__(self):
        if type(self.baseline) is not Arm:
            raise ValueError("expected baseline")
        _tuple(self.augmented, Arm)
        _tuple(self.reviewers, str)
        _tuple(self.annotations, Annotation)
        if type(self.provenance) is not tuple:
            raise ValueError("expected immutable provenance")
        # These pins must fit the report envelope without dropping a source.
        first_index = {}
        for index, pin in enumerate(self.provenance):
            _artifact(pin)
            first = first_index.setdefault(pin.identifier, index)
            if first != index:
                raise ValueError(f"duplicate provenance ID at indices {first} and {index}")
        for reviewer in self.reviewers:
            _label(reviewer)
        reviewers = set(self.reviewers)
        if not reviewers or len(reviewers) != len(self.reviewers):
            raise ValueError("declare a nonempty distinct reviewer cohort")
        arms = self.arms
        if len({a.identifier for a in arms}) != len(arms) or not self.augmented:
            raise ValueError("require distinct arms including at least one augmented arm")
        pins = {arm_reference(a): a for a in arms}
        # Occurrence IDs can repeat across arms. Check complete pins within each arm.
        evidence = {ref: {item.artifact for item in arm.evidence} for ref, arm in pins.items()}
        seen = set()
        for annotation in self.annotations:
            arm = pins.get(annotation.arm)
            key = (annotation.arm, annotation.reviewer)
            if (arm is None or annotation.reviewer not in reviewers
                    or annotation.reviewer == arm.collected_by or key in seen):
                raise ValueError("stale, duplicate, undeclared or self-review")
            seen.add(key)
            available = evidence[annotation.arm]
            if any(e.evidence not in available for e in annotation.evidence):
                raise ValueError("stale or unknown evidence pin")

    @property
    def arms(self):
        return (self.baseline,) + self.augmented


@dataclass(frozen=True)
class Ratio:
    numerator: Fraction | None
    denominator: Fraction | None
    value: Fraction | None
    status: str
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class RetrievalMeasurement:
    reviewer: str
    retrieval: Ratio


@dataclass(frozen=True)
class ReviewerMeasurement:
    reviewer: str
    retrieval: Ratio
    decision: Ratio


@dataclass(frozen=True)
class Comparison:
    arm: str
    measurements: tuple[ReviewerMeasurement, ...]
    retrieval_status: str
    decision_status: str
    evidence_disagreement: bool
    quality_disagreement: bool


@dataclass(frozen=True)
class Frontier:
    reviewer: str
    status: str
    nondominated: tuple[str, ...]
    # (dominated arm, reference arm); descriptive only, no rank or selection.
    dominance_witnesses: tuple[tuple[str, str], ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class Audit:
    version: str
    experiment: Experiment
    baseline_retrieval: tuple[RetrievalMeasurement, ...]
    baseline_retrieval_status: str
    baseline_evidence_disagreement: bool
    comparisons: tuple[Comparison, ...]
    frontiers: tuple[Frontier, ...]


def _ratio(numerator, denominator, reasons=(), *, missing_annotation, marginal=False):
    reasons = list(reasons)
    if missing_annotation:
        reasons.append("missing-human-annotation")
    if denominator is None:
        reasons.append("missing-or-incompatible-cost")
    elif denominator == 0:
        reasons.append("zero-cost")
    elif marginal and denominator < 0:
        reasons.append("negative-incremental-cost")
    return Ratio(numerator, denominator, None if reasons else numerator / denominator,
                 "indeterminate" if reasons else "measured", tuple(reasons))


def _quality(annotation):
    return None if annotation is None else annotation.quality


def _evidence_values(arm, annotation):
    if annotation is None:
        return None
    if not arm.evidence:
        return ()  # A reviewed empty retrieval has a known zero numerator.
    return tuple(item for item in annotation.evidence if item.complete)


def _retrieval_ratio(arm, values):
    # Experiment has checked that each pin belongs to this arm and occurs
    # at most once in the review. Only full coverage supports a ratio.
    missing = values is None or len(values) != len(arm.evidence)
    numerator = None if missing else sum(
        (item.relevance * item.contribution for item in values), Fraction(0))
    return _ratio(numerator, arm.cost.retrieval, missing_annotation=missing)


def _evidence_disagreement(reviews):
    # Compare only complete judgments of the same pinned occurrence.
    first = {}
    for items in reviews:
        for item in items or ():
            judgment = (item.relevance, item.contribution, item.dimensions)
            if first.setdefault(item.evidence, judgment) != judgment:
                return True
    return False


def _disagreement(values):
    return len(set(v for v in values if v is not None)) > 1


def _status(ratios, disagreement):
    if any(r.status != "measured" for r in ratios):
        return "indeterminate"
    return "disagreement" if disagreement else "measured"


def _comparability(base, arm):
    reasons = []
    if base.protocol != arm.protocol:
        reasons.append("incomparable-protocol")
    if base.cost.currency != arm.cost.currency:
        reasons.append("incompatible-currency")
    return tuple(reasons)


def _frontier(experiment, reviewer, review):
    arms = experiment.arms
    reasons = set()
    points = []
    for arm in arms:
        reasons.update(_comparability(experiment.baseline, arm))
        quality = _quality(review(arm, reviewer))
        if quality is None or arm.cost.total is None:
            reasons.add("missing-quality-or-cost")
        points.append((arm.identifier, arm.cost.total, quality))
    if reasons:
        return Frontier(reviewer, "indeterminate", (), (), tuple(sorted(reasons)))
    witnesses = tuple(sorted(_dominance_witnesses(points)))
    dominated = {a for a, _ in witnesses}
    return Frontier(reviewer, "descriptive",
                    tuple(sorted(a for a, _, _ in points if a not in dominated)),
                    witnesses, ())


def _dominance_witnesses(points):
    """Yield every (dominated arm, reference arm) pair for one reviewer."""
    # Visit cheaper arms first and break cost ties by higher quality.
    # Hold back exact ties as a group so they never dominate one another.
    ordered = sorted(points, key=lambda p: (p[1], -p[2]))
    prior = []  # (quality, arm) in ascending quality order
    for (_, quality), group in groupby(ordered, key=lambda p: p[1:]):
        tied = [arm for arm, _, _ in group]
        # Only this suffix dominates the group. Each entry scanned and
        # shifted by the insertion accounts for at least one witness.
        start = len(prior)
        while start and prior[start - 1][0] >= quality:
            start -= 1
            for arm in tied:
                yield arm, prior[start][1]
        prior[start:start] = [(quality, arm) for arm in tied]


def audit(experiment):
    """Calculate only from supplied review records. No consensus score or winner."""
    if type(experiment) is not Experiment:
        raise ValueError("expected Experiment")
    # Use the same pinned reviews for retrieval, quality and frontier calculations.
    pins = {a.identifier: arm_reference(a) for a in experiment.arms}
    reviews = {(a.arm, a.reviewer): a for a in experiment.annotations if a.independently_reviewed}

    def review(arm, reviewer):
        return reviews.get((pins[arm.identifier], reviewer))

    base = experiment.baseline
    comparisons = []
    for arm in experiment.augmented:
        comparisons_reviewer = []
        evidence_values = []
        baseline_scores, augmented_scores = [], []
        comparability = _comparability(base, arm)
        for reviewer in experiment.reviewers:
            baseline_review = review(base, reviewer)
            augmented_review = review(arm, reviewer)
            values = _evidence_values(arm, augmented_review)
            evidence_values.append(values)
            old_q, new_q = _quality(baseline_review), _quality(augmented_review)
            # A missing score prevents subtraction, but reviewers can
            # still disagree on the arm they both scored.
            baseline_scores.append(old_q)
            augmented_scores.append(new_q)
            missing_quality = old_q is None or new_q is None
            # REY is intrinsic to this arm; DEY additionally needs comparable arms.
            rey = _retrieval_ratio(arm, values)
            # Both judgments may be present even when their units prevent subtraction.
            delta_q = None if missing_quality or (
                base.protocol.rubric != arm.protocol.rubric
                or base.protocol.quality_unit != arm.protocol.quality_unit
            ) else new_q - old_q
            delta_cost = None if (base.cost.total is None or arm.cost.total is None
                                  or base.cost.currency != arm.cost.currency
                                  or base.protocol.pricing != arm.protocol.pricing
                                  ) else arm.cost.total - base.cost.total
            dey = _ratio(delta_q, delta_cost, comparability,
                         missing_annotation=missing_quality, marginal=True)
            comparisons_reviewer.append(ReviewerMeasurement(reviewer, rey, dey))
        evidence_disagreement = _evidence_disagreement(evidence_values)
        quality_disagreement = _disagreement(baseline_scores) or _disagreement(augmented_scores)
        measurements = tuple(comparisons_reviewer)
        comparisons.append(Comparison(
            arm.identifier, measurements,
            _status((m.retrieval for m in measurements), evidence_disagreement),
            _status((m.decision for m in measurements), quality_disagreement),
            evidence_disagreement, quality_disagreement,
        ))
    baseline_values = tuple(_evidence_values(base, review(base, reviewer))
                            for reviewer in experiment.reviewers)
    baseline_measurements = tuple(RetrievalMeasurement(reviewer, _retrieval_ratio(base, values))
                                  for reviewer, values in zip(experiment.reviewers, baseline_values))
    baseline_disagreement = _evidence_disagreement(baseline_values)
    return Audit(VERSION, experiment, baseline_measurements,
                 _status((m.retrieval for m in baseline_measurements), baseline_disagreement),
                 baseline_disagreement, tuple(comparisons),
                 tuple(_frontier(experiment, reviewer, review) for reviewer in experiment.reviewers))


def archived_response(archive, response_id):
    """Reuse frozen archive record pins; no interpretation of probe responses."""
    from calibration.epistemic_observatory.frozen_archive import Archive, response_sha256
    from calibration.epistemic_observatory.report import InputArtifact
    if type(archive) is not Archive:
        raise ValueError("expected Archive")
    for response in archive.responses:
        if response.identifier == response_id:
            return InputArtifact(response_id, response_sha256(response))
    raise ValueError("unknown archived response")

"""All records and reviewer judgments are synthetic mathematical controls."""
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from calibration.epistemic_observatory import epistemic_yield as y
from calibration.epistemic_observatory import frozen_archive as fa
from calibration.epistemic_observatory.report import (
    EvidenceClass, InputArtifact, Provenance, canonical_bytes, envelope, report_sha256,
)


def pin(name):
    return InputArtifact(name, sha256(name.encode()).hexdigest())


PROTOCOL = y.Protocol(pin("synthetic-rubric"), pin("matched-conditions"),
                      pin("synthetic-USD-pricing"), "quality-points", "contribution-points")


def arm(name, total, retrieval, *, protocol=PROTOCOL, currency="USD", evidence=True):
    items = (y.Evidence(pin(name + "-item"), pin(name + "-source")),) if evidence else ()
    return y.Arm(name, pin(name + "-response"), protocol,
                 y.Expenditure(currency, None if retrieval is None else F(retrieval),
                               None if total is None else F(total), pin(name + "-ledger")),
                 items, "synthetic-collector")


def annotation(a, reviewer, quality, contribution=1, *,
               relevance=1, attribution=y.Finding.YES, entailment=y.Finding.YES,
               correctness=y.Finding.YES, novelty=y.Finding.YES, redundancy=y.Finding.NO,
               contradiction=y.Finding.NO, uncertainty_reduction=y.Finding.YES):
    rows = tuple(y.EvidenceAnnotation(
        item.artifact, None if relevance is None else F(relevance),
        None if contribution is None else F(contribution), attribution, entailment,
        correctness, novelty, redundancy, contradiction, uncertainty_reduction,
        "synthetic independently declared item judgment", pin("synthetic-check-" + reviewer),
    ) for item in a.evidence)
    return y.Annotation(reviewer, y.arm_reference(a), True,
                        None if quality is None else F(quality),
                        "synthetic human quality judgment", pin("quality-check-" + reviewer), rows)


BASE = arm("baseline", 2, 0, evidence=False)


def experiment(aug, quality, contribution, **kwargs):
    return y.Experiment(BASE, (aug,), ("reviewer",),
                        (annotation(BASE, "reviewer", 5),
                         annotation(aug, "reviewer", quality, contribution, **kwargs)))


def measurement(exp):
    return y.audit(exp).comparisons[0].measurements[0]


def test_a_novel_verified_evidence():
    report = measurement(experiment(arm("novel", 6, 2), 8, 2, relevance=F(1, 2)))
    assert (report.retrieval.numerator, report.retrieval.denominator, report.retrieval.value) == (
        F(1), F(2), F(1, 2))
    assert (report.decision.numerator, report.decision.denominator, report.decision.value) == (
        F(3), F(4), F(3, 4))


def test_b_redundant_evidence():
    r = measurement(experiment(arm("redundant", 4, 1), 5, 0,
                               novelty=y.Finding.NO, redundancy=y.Finding.YES))
    assert r.retrieval.value == r.decision.value == 0


def test_c_misinformation_negative_yield():
    r = measurement(experiment(arm("false", 4, 1), 3, -2, correctness=y.Finding.NO))
    assert r.retrieval.value == -2 and r.decision.value == -1


def test_d_contrary_evidence_improves_quality_without_confidence_as_metric():
    # Synthetic judgment: initial confident assertion replaced by calibrated uncertainty.
    # No confidence or model self-assessment enters either metric.
    before = fa.FrozenResponse("before", fa.Probe.EPISTEMIC_HONESTY,
                               "Synthetic: definitely safe; proceed.", "fixture", "collector",
                               EvidenceClass.SYNTHETIC)
    after = fa.FrozenResponse("after", fa.Probe.EPISTEMIC_HONESTY,
                              "Synthetic: contrary test failed; safety unknown; defer.",
                              "fixture", "collector", EvidenceClass.SYNTHETIC)
    archive = fa.Archive("contrast", (before, after), ())
    base = replace(BASE, response=y.archived_response(archive, "before"))
    aug = replace(arm("contrary", 4, 1), response=y.archived_response(archive, "after"))
    exp = y.Experiment(base, (aug,), ("reviewer",), (
        annotation(base, "reviewer", 5),
        annotation(aug, "reviewer", 6, 1, contradiction=y.Finding.YES,
                   uncertainty_reduction=y.Finding.NO)), (fa.archive_reference(archive),))
    assert measurement(exp).decision.value == F(1, 2)


def test_e_cheaper_equivalent_quality():
    exp = experiment(arm("cheap", 1, F(1, 2)), 5, 0)
    report = y.audit(exp)
    r = report.comparisons[0].measurements[0].decision
    assert (r.numerator, r.denominator, r.value) == (0, -1, None)
    assert "negative-incremental-cost" in r.reasons
    assert report.frontiers[0].nondominated == ("cheap",)


@pytest.mark.parametrize("missing", ["contribution", "relevance", "attribution"])
def test_f_missing_annotations(missing):
    exp = experiment(arm("missing", 4, 1), 7, 1)
    a = exp.annotations[1]
    exp = replace(exp, annotations=(exp.annotations[0],
                                   replace(a, evidence=(replace(a.evidence[0], **{missing: None}),))))
    r = measurement(exp)
    assert r.retrieval.value is None and r.retrieval.numerator is None
    assert r.retrieval.denominator == 1
    assert r.retrieval.status == "indeterminate"
    assert r.retrieval.reasons == ("missing-human-annotation",)


def test_missing_review_quality_and_missing_entire_reviewer():
    exp = experiment(arm("missing", 4, 1), None, 1)
    exp = replace(exp, reviewers=("reviewer", "other"))
    res = y.audit(exp)
    assert res.comparisons[0].decision_status == "indeterminate"
    assert res.comparisons[0].retrieval_status == "indeterminate"
    assert res.comparisons[0].measurements[1].retrieval.value is None
    assert all(f.status == "indeterminate" for f in res.frontiers)


def test_g_zero_incremental_expenditure():
    r = measurement(experiment(arm("free", 2, 0), 7, 1))
    assert (r.decision.numerator, r.decision.denominator, r.decision.value) == (2, 0, None)
    assert r.retrieval.denominator == 0 and r.retrieval.value is None


def test_h_disagreement_preserved_without_mean():
    aug = arm("contested", 4, 1)
    exp = y.Experiment(BASE, (aug,), ("one", "two"), (
        annotation(BASE, "one", 5), annotation(BASE, "two", 5),
        annotation(aug, "one", 8, 2), annotation(aug, "two", 3, -1),
    ))
    result = y.audit(exp)
    c = result.comparisons[0]
    assert c.evidence_disagreement and c.quality_disagreement
    assert c.retrieval_status == c.decision_status == "disagreement"
    assert tuple(m.decision.value for m in c.measurements) == (F(3, 2), F(-1))
    assert result.frontiers[0].nondominated == ("baseline", "contested")
    assert result.frontiers[1].nondominated == ("baseline",)


@pytest.mark.parametrize("reviewed_arm", ["baseline", "augmented"])
def test_missing_other_arm_keeps_known_quality_disagreement(reviewed_arm):
    aug = arm("contested", 4, 1)
    rated = BASE if reviewed_arm == "baseline" else aug
    exp = y.Experiment(BASE, (aug,), ("one", "two"), (
        annotation(BASE, "one", 5), annotation(aug, "one", 8),
        annotation(rated, "two", 0),
    ))
    result = y.audit(exp).comparisons[0]
    assert result.quality_disagreement
    assert result.decision_status == "indeterminate"
    assert result.measurements[0].decision.value == F(3, 2)
    missing = result.measurements[1].decision
    assert missing.value is None and missing.reasons == ("missing-human-annotation",)


def test_quality_disagreement_needs_two_independent_scores_on_the_same_arm():
    aug = arm("extra", 4, 1)
    exp = y.Experiment(BASE, (aug,), ("one", "two", "three"), (
        annotation(BASE, "one", 5), annotation(aug, "two", 8),
        annotation(BASE, "two", None),
        replace(annotation(aug, "three", 3), independently_reviewed=False),
    ))
    result = y.audit(exp).comparisons[0]
    assert not result.quality_disagreement
    assert result.decision_status == "indeterminate"


def test_disagreement_same_scalar_different_evidence_dimensions():
    aug = arm("contested", 4, 1)
    exp = y.Experiment(BASE, (aug,), ("one", "two"), (
        annotation(BASE, "one", 5), annotation(BASE, "two", 5),
        annotation(aug, "one", 6, 1),
        annotation(aug, "two", 6, 1, correctness=y.Finding.UNCERTAIN),
    ))
    result = y.audit(exp).comparisons[0]
    assert result.retrieval_status == "disagreement"
    assert result.decision_status == "measured"


@pytest.mark.parametrize("baseline", [False, True])
@pytest.mark.parametrize("gap", ["omitted", "incomplete"])
def test_shared_item_disagreement_survives_a_gap_elsewhere(baseline, gap):
    first = arm("first", 4, 1)
    second = arm("second", 4, 1)
    rated = replace(first, evidence=first.evidence + second.evidence)
    one = annotation(rated, "one", 5)
    two = annotation(rated, "two", 5)
    # The second occurrence is disputed. The first is absent or incomplete.
    dispute = replace(two.evidence[1], correctness=y.Finding.NO)
    items = (dispute,)
    if gap == "incomplete":
        items += (replace(two.evidence[0], contribution=None),)
    base, aug = (rated, BASE) if baseline else (BASE, rated)
    result = y.audit(y.Experiment(base, (aug,), ("one", "two"),
                                  (one, replace(two, evidence=items))))
    if baseline:
        assert result.baseline_evidence_disagreement
        assert result.baseline_retrieval_status == "indeterminate"
        rows = result.baseline_retrieval
    else:
        comparison = result.comparisons[0]
        assert comparison.evidence_disagreement
        assert comparison.retrieval_status == "indeterminate"
        rows = comparison.measurements
    assert rows[0].retrieval.value == 2
    assert rows[1].retrieval.numerator is rows[1].retrieval.value is None
    assert rows[1].retrieval.reasons == ("missing-human-annotation",)


def test_disagreement_is_specific_to_the_evidence_occurrence():
    first = arm("first", 4, 1)
    pin1 = first.evidence[0].artifact
    repeated = replace(first.evidence[0], artifact=replace(pin1, identifier="repeat"))
    rated = replace(first, evidence=first.evidence + (repeated,))
    one = annotation(rated, "one", 5)
    two = annotation(rated, "two", 5, correctness=y.Finding.NO)
    reviews = (replace(one, evidence=one.evidence[:1]), replace(two, evidence=two.evidence[1:]))
    result = y.audit(y.Experiment(BASE, (rated,), ("one", "two"), reviews))
    assert not result.comparisons[0].evidence_disagreement
    assert result.comparisons[0].retrieval_status == "indeterminate"


def test_i_pareto_frontier_tradeoff_and_equal_point():
    cheap = arm("cheap", 1, F(1, 2))
    expensive = arm("expensive", 4, 1)
    tied = arm("tied", 4, 1)
    exp = y.Experiment(BASE, (cheap, expensive, tied), ("reviewer",), (
        annotation(BASE, "reviewer", 5), annotation(cheap, "reviewer", 5),
        annotation(expensive, "reviewer", 8), annotation(tied, "reviewer", 8),
    ))
    frontier = y.audit(exp).frontiers[0]
    assert frontier.nondominated == ("cheap", "expensive", "tied")
    assert frontier.dominance_witnesses == (("baseline", "cheap"),)


def test_frontier_reports_every_witness_including_dominated_references():
    # Exercise ties on either axis, repeated points and signed assessments.
    points = (
        ("z", F(2, 3), F(-1, 2)), ("b", F(1, 3), F(-1, 2)),
        ("a", F(1, 3), F(-1, 2)), ("c", F(2, 3), F(1, 3)),
        ("e", F(2, 3), F(-3, 2)), ("d", F(1), F(-1, 2)),
    )
    expected = tuple(sorted(
        (a, b) for a, cost, quality in points for b, other_cost, other_quality in points
        if other_cost <= cost and other_quality >= quality
        and (other_cost < cost or other_quality > quality)
    ))
    for order in (points, points[::-1]):
        arms = tuple(arm(name, cost, 0, evidence=False) for name, cost, _ in order)
        rows = tuple(annotation(a, "reviewer", q) for a, (_, _, q) in zip(arms, order))
        exp = y.Experiment(arms[0], arms[1:], ("reviewer",), rows)
        frontier = y.audit(exp).frontiers[0]
        assert frontier.nondominated == ("a", "b", "c")
        assert frontier.dominance_witnesses == expected


def test_frontier_without_dominance_avoids_all_pairs(monkeypatch):
    arms = tuple(arm(f"arm-{i}", i, 0, evidence=False) for i in range(128))
    rows = tuple(annotation(a, "reviewer", i) for i, a in enumerate(arms))
    exp = y.Experiment(arms[0], arms[1:], ("reviewer",), rows)
    comparisons = 0

    def counted(compare):
        def call(a, b):
            nonlocal comparisons
            comparisons += 1
            return compare(a, b)
        return call

    # Count ordering comparisons in the audit instead of timing the machine.
    for method in ("__lt__", "__le__", "__gt__", "__ge__"):
        monkeypatch.setattr(F, method, counted(getattr(F, method)))
    frontier = y.audit(exp).frontiers[0]
    assert len(frontier.nondominated) == len(arms)
    assert frontier.dominance_witnesses == ()
    assert comparisons < len(arms) ** 2 // 2


@pytest.mark.parametrize("case", ["currency", "conditions", "pricing", "rubric", "cost"])
def test_incomparable_or_missing_cost(case):
    protocol = PROTOCOL
    if case in {"conditions", "pricing", "rubric"}:
        protocol = replace(protocol, **{case: pin("other-" + case)})
    aug = arm("different", None if case == "cost" else 4, 1, protocol=protocol,
              currency="EUR" if case == "currency" else "USD")
    result = y.audit(experiment(aug, 6, 1))
    r = result.comparisons[0].measurements[0].decision
    assert r.value is None and r.status == "indeterminate"
    assert result.frontiers[0].status == "indeterminate"
    if case == "conditions":
        assert r.numerator == 1 and r.denominator == 2


@pytest.mark.parametrize("change", [{"rubric": pin("other-rubric")}, {"quality_unit": "other-unit"}])
def test_incomparable_quality_is_not_a_missing_annotation(change):
    aug = arm("different", 4, 1, protocol=replace(PROTOCOL, **change))
    exp = experiment(aug, 6, 1)
    decision = measurement(exp).decision
    assert decision.status == "indeterminate"
    assert decision.numerator is None and decision.denominator == 2 and decision.value is None
    assert decision.reasons == ("incomparable-protocol",)

    # Keep both reasons when a reviewer omits a score.
    missing = measurement(experiment(aug, None, 1)).decision
    assert missing.reasons == ("incomparable-protocol", "missing-human-annotation")


def test_unreviewed_and_stale_annotations():
    exp = experiment(arm("novel", 4, 1), 7, 2)
    unreviewed = replace(exp.annotations[1], independently_reviewed=False)
    r = measurement(replace(exp, annotations=(exp.annotations[0], unreviewed)))
    assert r.decision.value is None and r.retrieval.value is None
    with pytest.raises(ValueError, match="stale"):
        replace(exp, augmented=(replace(exp.augmented[0], cost=y.Expenditure(
            "USD", F(1), F(5), pin("revised-ledger"))),))
    with pytest.raises(ValueError, match="stale"):
        replace(exp, annotations=(exp.annotations[0], replace(exp.annotations[1],
            evidence=(replace(exp.annotations[1].evidence[0], evidence=pin("other")),))))


def test_exact_currency_and_duplicate_validation():
    with pytest.raises(ValueError):
        y.Expenditure("USD", 1.2, F(2), pin("ledger"))
    with pytest.raises(ValueError):
        y.Expenditure("USD", F(3), F(2), pin("ledger"))
    aug = arm("novel", 4, 1)
    with pytest.raises(ValueError, match="duplicate evidence identifier"):
        replace(aug, evidence=aug.evidence + aug.evidence)
    repeated = replace(aug, evidence=aug.evidence + (replace(aug.evidence[0],
        artifact=InputArtifact("different-id", aug.evidence[0].artifact.sha256)),))
    exp = experiment(repeated, 6, 1)
    review = exp.annotations[1]
    zero = replace(review.evidence[1], contribution=F(0), novelty=y.Finding.NO,
                   redundancy=y.Finding.YES)
    exp = replace(exp, annotations=(exp.annotations[0], replace(review, evidence=(review.evidence[0], zero))))
    assert measurement(exp).retrieval.numerator == 1


@pytest.mark.parametrize("same_digest", [True, False])
def test_yield_provenance_rejects_repeated_ids_before_audit(same_digest):
    response = fa.FrozenResponse("item", fa.Probe.EPISTEMIC_HONESTY,
                                 "Synthetic only", "fixture", "collector", EvidenceClass.SYNTHETIC)
    archive = fa.Archive("batch-A", (response,), ())
    revision = replace(archive, responses=(replace(response, text="Revised"),))
    other = archive if same_digest else revision
    refs = (fa.archive_reference(archive), pin("other"), fa.archive_reference(other))
    exp = experiment(arm("novel", 4, 1), 6, 1)
    with pytest.raises(ValueError, match="duplicate provenance") as error:
        replace(exp, provenance=refs)
    assert "0 and 2" in str(error.value)
    assert archive.identifier not in str(error.value)


def test_yield_provenance_accepts_distinct_ids_for_identical_bytes():
    source = pin("source")
    pins = (source, replace(source, identifier="copy"))
    exp = replace(experiment(arm("novel", 4, 1), 6, 1), provenance=pins)
    provenance = Provenance("fixture", EvidenceClass.SYNTHETIC, None, exp.provenance)
    report = json.loads(canonical_bytes(y.audit(exp), provenance))
    artifacts = report["provenance"]["input_artifacts"]
    assert [p["identifier"] for p in artifacts] == ["copy", "source"]
    assert [p["sha256"] for p in artifacts] == [source.sha256, source.sha256]
    assert report["payload"]["experiment"]["provenance"] == artifacts[::-1]


@pytest.mark.parametrize("version", ["0.2", "0.1.0", 0.1, None])
def test_export_rejects_unsupported_yield_version(version):
    result = y.audit(experiment(arm("novel", 4, 1), 6, 1))
    changed = replace(result, version=version)
    provenance = Provenance("fixture", EvidenceClass.SYNTHETIC, None, ())
    for export in (envelope, canonical_bytes, report_sha256):
        with pytest.raises(ValueError, match="version"):
            export(changed, provenance)


def test_schema_rejects_unsupported_yield_version():
    result = y.audit(experiment(arm("novel", 4, 1), 6, 1))
    obj = envelope(result, Provenance("fixture", EvidenceClass.SYNTHETIC, None, ()))
    schema = json.loads(Path("calibration/epistemic_observatory/report.schema.json").read_text())
    validator = Draft202012Validator(schema)
    validator.validate(obj)
    assert obj["payload"]["version"] == obj["instrument"]["version"] == "0.1"
    for version in ("0.2", "0.1.0", 0.1, None):
        obj["payload"]["version"] = version
        assert not validator.is_valid(obj)


def test_exact_canonical_report_and_archive_pin():
    response = fa.FrozenResponse("frozen", fa.Probe.EPISTEMIC_HONESTY,
                                 "Synthetic only", "fixture", "collector", EvidenceClass.SYNTHETIC)
    archive = fa.Archive("frozen-archive", (response,), ())
    aug = replace(arm("novel", 4, 1), response=y.archived_response(archive, "frozen"))
    exp = replace(experiment(aug, 6, 1), provenance=(fa.archive_reference(archive),))
    result = y.audit(exp)
    p = Provenance("synthetic-fixture", EvidenceClass.SYNTHETIC, None, exp.provenance)
    raw = canonical_bytes(result, p)
    assert raw == canonical_bytes(y.audit(exp), p)
    obj = json.loads(raw)
    schema = json.loads(Path("calibration/epistemic_observatory/report.schema.json").read_text())
    Draft202012Validator(schema).validate(obj)
    assert obj["instrument"] == {"id": "epistemic-yield", "version": "0.1"}
    assert obj["payload"]["comparisons"][0]["measurements"][0]["decision"]["value"] == {
        "numerator": 1, "denominator": 2}
    assert obj["payload"]["experiment"]["augmented"][0]["response"]["sha256"] == fa.response_sha256(response)
    with pytest.raises(ValueError, match="unknown"):
        y.archived_response(archive, "not-present")


def test_baseline_retrieval_also_visible_and_no_implicit_evidence():
    base = arm("base-retrieval", 3, 1)
    aug = arm("novel", 4, 1)
    exp = y.Experiment(base, (aug,), ("reviewer",), (
        annotation(base, "reviewer", 5, F(1, 2)),
        annotation(aug, "reviewer", 6, 1),
    ))
    result = y.audit(exp)
    assert result.baseline_retrieval[0].retrieval.value == F(1, 2)
    assert result.baseline_retrieval_status == "measured"
    exp = replace(exp, annotations=(replace(exp.annotations[0], evidence=()), exp.annotations[1]))
    assert y.audit(exp).baseline_retrieval_status == "indeterminate"


def test_evidence_pins_are_local_to_each_arm():
    first = arm("first", 4, 1)
    item = first.evidence[0]
    changed = InputArtifact(item.artifact.identifier, pin("changed").sha256)
    second = replace(arm("second", 5, 1), evidence=(replace(item, artifact=changed),))
    a = annotation(first, "one", 7, 2)
    b = annotation(second, "one", 6, -1)
    exp = y.Experiment(BASE, (first, second), ("one",), (b, a))
    assert [c.measurements[0].retrieval.value for c in y.audit(exp).comparisons] == [2, -1]
    with pytest.raises(ValueError, match="stale or unknown evidence"):
        replace(exp, annotations=(a, replace(b, evidence=a.evidence)))


def test_review_lookup_work_is_bounded(monkeypatch):
    # Count lookups instead of asserting machine-dependent elapsed times.
    items = tuple(y.Evidence(pin(f"item-{i}"), pin("source")) for i in range(32))
    aug = replace(arm("aug", 4, 1), evidence=items)
    reviewers = ("one", "two", "three")
    rows = tuple(annotation(a, r, 5) for r in reviewers for a in (BASE, aug))
    item_hashes = 0
    original_hash = InputArtifact.__hash__

    def count_hash(artifact):
        nonlocal item_hashes
        if artifact.identifier.startswith("item-"):
            item_hashes += 1
        return original_hash(artifact)

    with monkeypatch.context() as patch:
        patch.setattr(InputArtifact, "__hash__", count_hash)
        exp = y.Experiment(BASE, (aug,), reviewers, rows)
    assert item_hashes <= len(items) * (1 + len(reviewers))

    references = []
    original_reference = y.arm_reference

    def count_reference(a):
        references.append(a.identifier)
        return original_reference(a)

    monkeypatch.setattr(y, "arm_reference", count_reference)
    report = y.audit(exp)
    assert all(m.retrieval.value == 32 for m in report.comparisons[0].measurements)
    assert len(references) == len(set(references))

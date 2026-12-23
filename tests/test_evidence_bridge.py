from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from jsonschema import Draft202012Validator

from calibration.epistemic_circularity import circularity as circ
from calibration.counterfactual_coherence import coherence as cf
from calibration.epistemic_observatory import evidence_bridge as b
from calibration.epistemic_observatory import frozen_archive
from calibration.epistemic_observatory.frozen_archive import parse_archive, archive_reference, manifest


ROOT = Path(__file__).resolve().parents[1] / "calibration/epistemic_observatory"
ARCHIVE = parse_archive((ROOT / "archive_fixtures/synthetic.json").read_bytes())
SCHEMA = json.loads((ROOT / "report.schema.json").read_text())


def pins(response_id="r1"):
    inventory = manifest(ARCHIVE)
    r = next(r for r in inventory["responses"] if r["identifier"] == response_id)
    annotations = [a for a in inventory["annotations"] if a["response_id"] == response_id]
    return tuple(b.EvidencePin(response_id, r["response_sha256"], a["identifier"],
                               a["annotation_sha256"]) for a in annotations) or (
        b.EvidencePin(response_id, r["response_sha256"]),)


def make(spec, identifier="interpretation"):
    bindings = tuple(b.Binding(t, "synthetic mapping rationale", pins() if required else ())
                     for t, required in b._targets(spec).items())
    return b.Interpretation(identifier, archive_reference(ARCHIVE), "author",
                            "declared interpretation", "synthetic only", spec, bindings)


def review(plan, disposition=b.Disposition.ACCEPT, reviewer="reviewer"):
    return b.Review(reviewer, b.interpretation_reference(plan).sha256, disposition, "declared review")


GRAPH = circ.Graph((circ.Node("a", circ.Kind.CLAIM),),
                   (circ.Edge("a", "a", circ.Relation.DEPENDS_ON),))
PLAN = cf.Plan((cf.Expectation("e", "base", "variant", "declared", "q", cf.Relation.INVARIANT),))
SNAPSHOTS = (cf.Snapshot("base", (cf.Observation("a", "q", "s", "x"),
                                  cf.Observation("b", "q", "s", "y"))),
             cf.Snapshot("variant", (cf.Observation("c", "q", "s", None),)))


@pytest.mark.parametrize("spec,instrument", [
    (b.CircularityInput(GRAPH), "epistemic-circularity"),
    (b.RetentionInput(("a", None, "a"), 1), "boundary-retention"),
    (b.MotifInput((GRAPH, None, GRAPH), ("a",), 1), "motif-persistence"),
    (b.CounterfactualInput(PLAN, SNAPSHOTS), "counterfactual-coherence"),
])
def test_all_four_envelopes_and_pins(spec, instrument):
    plan = make(spec)
    result = b.measure(ARCHIVE, plan, (review(plan),))
    data = json.loads(result.report_bytes)
    Draft202012Validator(SCHEMA).validate(data)
    assert data["instrument"]["id"] == instrument
    assert len(data["provenance"]["input_artifacts"]) == 3
    assert data["provenance"]["evidence_class"] == "synthetic"
    assert b.measure(ARCHIVE, plan, (review(plan),)) == result


@pytest.mark.parametrize("spec", [
    b.CircularityInput(circ.Graph((circ.Node("\ud800", circ.Kind.CLAIM),), ())),
    b.RetentionInput(("\U0001f680", None, "\ud83d\ude80"), 1),
    b.MotifInput((GRAPH,), ("\udfff",), 1),
    b.CounterfactualInput(PLAN, (cf.Snapshot("base", (
        cf.Observation("a", "q", "s", "\ud83d\ude80"),
    )),)),
])
def test_interpretation_rejects_surrogates_in_nested_inputs(spec):
    with pytest.raises(ValueError, match="surrogate"):
        b.interpretation_bytes(make(spec))


def test_interpretation_preserves_supplementary_characters():
    states = ("\U0001f680", None, "\U0001f681")
    plan = make(b.RetentionInput(states, 1))
    assert json.loads(b.interpretation_bytes(plan))["spec"]["states"] == list(states)


def test_review_bytes_match_existing_report_pin_in_supplied_order():
    plan = make(b.RetentionInput(("a", "b"), 1), "study")
    reviews = (replace(review(plan, reviewer="Zé"), rationale='A "quoted" line\n🚀'),
               review(plan, reviewer="A"))
    result = b.measure(ARCHIVE, plan, reviews)
    raw = b.review_bytes(result.reviews)
    inputs = json.loads(result.report_bytes)["provenance"]["input_artifacts"]
    assert {"identifier": "study-reviews", "sha256": sha256(raw).hexdigest()} in inputs
    rows = json.loads(raw)
    assert [r["reviewer"] for r in rows] == ["Zé", "A"]
    assert rows[0]["rationale"] == reviews[0].rationale
    assert b.review_bytes(reviews[::-1]) != raw


def test_review_bytes_preserve_the_reference_encoding():
    declaration = b.Review("Zé", "a" * 64, b.Disposition.DISPUTE, "line 1\nline 2")
    assert b.review_bytes((declaration,)) == (
        b'[{"disposition":"dispute","rationale":"line 1\\nline 2",'
        b'"reviewer":"Z\\u00e9","target_sha256":"' + b"a" * 64 + b'"}]'
    )


def test_review_bytes_retain_dissent_without_a_report():
    plan = make(b.RetentionInput(("a", "b"), 1))
    reviews = (review(plan, b.Disposition.DISPUTE), review(plan, b.Disposition.UNRESOLVED, "other"))
    result = b.measure(ARCHIVE, plan, reviews)
    assert result.report_bytes is None
    rows = json.loads(b.review_bytes(result.reviews))
    assert [row["disposition"] for row in rows] == ["dispute", "unresolved"]
    assert [row["reviewer"] for row in rows] == ["reviewer", "other"]
    assert b.review_bytes(()) == b"[]"


@pytest.mark.parametrize("reviews", [[], (None,)])
def test_review_bytes_require_typed_immutable_declarations(reviews):
    with pytest.raises(ValueError, match="immutable review declarations"):
        b.review_bytes(reviews)


def test_missing_disputed_and_stale_review():
    plan = make(b.RetentionInput(("a", "b"), 1))
    assert b.measure(ARCHIVE, plan, ()).report_bytes is None
    reviews = (review(plan), review(plan, b.Disposition.DISPUTE, "other"))
    assert b.measure(ARCHIVE, plan, reviews).reviews == reviews
    assert b.measure(ARCHIVE, plan, reviews).report_bytes is None
    with pytest.raises(ValueError, match="stale"):
        b.measure(ARCHIVE, replace(plan, rationale="changed"), (review(plan),))
    with pytest.raises(ValueError, match="self-review"):
        b.measure(ARCHIVE, plan, (review(plan, reviewer=plan.author),))


def test_stale_and_omitted_annotation_pins_rejected():
    plan = make(b.RetentionInput(("x", None), 1))
    binding = plan.bindings[-2]
    assert binding.target == "states/0"
    omitted = replace(binding, evidence=binding.evidence[:1])
    with pytest.raises(ValueError, match="omits"):
        b.validate_bindings(ARCHIVE, replace(plan, bindings=(plan.bindings[0], omitted, plan.bindings[-1])))
    bad = replace(binding, evidence=(replace(binding.evidence[0], annotation_sha256="0"*64),
                                    binding.evidence[1]))
    with pytest.raises(ValueError, match="stale"):
        b.validate_bindings(ARCHIVE, replace(plan, bindings=(plan.bindings[0], bad, plan.bindings[-1])))


@pytest.mark.parametrize("label", ["", " x", "x\t"])
def test_reject_invalid_state_before_review(label):
    plan = make(b.RetentionInput(("a b", None), 1))
    with pytest.raises(ValueError, match="trimmed labels"):
        replace(plan, spec=replace(plan.spec, states=(label, None)))


@pytest.mark.parametrize("label", ["", " x", "x\t"])
def test_reject_invalid_cycle_label_before_review(label):
    plan = make(b.MotifInput((GRAPH, None), ("a",), 1))
    with pytest.raises(ValueError, match="trimmed IDs"):
        replace(plan, spec=replace(plan.spec, cycle=(label,)))


@pytest.mark.parametrize("identifier", ["base", "unused"])
def test_reject_duplicate_snapshot_id_before_review(identifier):
    first, second = SNAPSHOTS
    snapshots = (replace(first, identifier=identifier), second)
    plan = make(b.CounterfactualInput(PLAN, snapshots))
    duplicate = replace(second, identifier=identifier)
    with pytest.raises(ValueError, match="duplicate snapshot identifier"):
        replace(plan, spec=replace(plan.spec, snapshots=(snapshots[0], duplicate)))


@pytest.mark.parametrize("spec,module,function", [
    (b.RetentionInput(("a b", None), 1), b.temporal, "measure_retention"),
    (b.MotifInput((GRAPH, None), ("missing node",), 1), b.temporal, "measure_motif"),
    # Observation IDs are local to a snapshot. The variant can be absent.
    (b.CounterfactualInput(PLAN, (SNAPSHOTS[0], replace(SNAPSHOTS[0], identifier="other"))),
     cf, "audit"),
])
def test_input_checks_do_not_run_instruments_before_acceptance(monkeypatch, spec, module, function):
    def unexpected(*args):
        pytest.fail("instrument ran before acceptance")

    monkeypatch.setattr(module, function, unexpected)
    plan = make(spec)
    dissent = review(plan, b.Disposition.DISPUTE)
    result = b.measure(ARCHIVE, plan, (dissent,))
    assert result.reviews == (dissent,)
    assert result.report_bytes is None


@pytest.mark.parametrize("archive_id", ["study", "study-reviews"])
def test_reject_colliding_artifact_ids_before_review(archive_id):
    archive = replace(ARCHIVE, identifier=archive_id)
    plan = make(b.RetentionInput(("a", "b"), 1), "study")
    with pytest.raises(ValueError, match="archive identifier"):
        replace(plan, archive=archive_reference(archive))


def test_similar_artifact_ids_stay_distinct():
    archive = replace(ARCHIVE, identifier="study-reviews-2")
    plan = replace(make(b.RetentionInput(("a", "b"), 1), "study"),
                   archive=archive_reference(archive))
    result = b.measure(archive, plan, (review(plan),))
    artifacts = json.loads(result.report_bytes)["provenance"]["input_artifacts"]
    assert [a["identifier"] for a in artifacts] == ["study", "study-reviews", "study-reviews-2"]


def test_coverage_and_archive_pin_fail_closed():
    plan = make(b.CircularityInput(GRAPH))
    with pytest.raises(ValueError, match="coverage"):
        replace(plan, bindings=())
    with pytest.raises(ValueError, match="needs evidence"):
        replace(plan, bindings=(replace(plan.bindings[0], evidence=()), plan.bindings[1]))
    with pytest.raises(ValueError, match="archive pin"):
        b.validate_bindings(replace(ARCHIVE, identifier="other"), plan)


def test_competing_interpretations_and_post_review():
    x = make(b.RetentionInput(("a", "b", "a"), 1))
    y = make(b.RetentionInput(("a", None, "a"), 1), "other")
    first = b.measure(ARCHIVE, x, (review(x),))
    second = b.measure(ARCHIVE, y, (review(y),))
    assert first.interpretation != second.interpretation
    assert first.report_sha256 != second.report_sha256
    dissent = b.Review("post-reviewer", first.report_sha256, b.Disposition.DISPUTE, "dispute")
    assert b.attach_report_reviews(first, (dissent,)) == (first, (dissent,))
    with pytest.raises(ValueError, match="stale"):
        b.attach_report_reviews(second, (dissent,))


def test_annotation_coverage_is_per_response_and_per_binding():
    plan = make(b.RetentionInput(("x", "y"), 1))
    lag, first, second = plan.bindings
    left, right = pins("r1")  # Two conflicting labels.
    abstention, = pins("r2")
    unannotated, = pins("r3")
    complete = replace(first, evidence=(right, abstention, unannotated, left))
    b.validate_bindings(ARCHIVE, replace(plan, bindings=(lag, complete, second)))

    # The first target's complete citations cannot cover omissions on the second.
    bare = replace(abstention, annotation_id=None, annotation_sha256=None)
    for incomplete in ((left, abstention), (left, right, bare)):
        with pytest.raises(ValueError, match="omits"):
            b.validate_bindings(ARCHIVE, replace(plan, bindings=(
                lag, complete, replace(second, evidence=incomplete),
            )))

    # The annotation and its digest are real, but they belong to a different response.
    wrong = replace(unannotated, annotation_id=left.annotation_id,
                    annotation_sha256=left.annotation_sha256)
    with pytest.raises(ValueError, match="mismatched annotation"):
        b.validate_bindings(ARCHIVE, replace(plan, bindings=(
            lag, complete, replace(second, evidence=(wrong,)),
        )))


def test_binding_checks_only_cited_records_after_checking_the_archive():
    # Sixteen uses of r1, which has two conflicting annotations. The archive
    # also includes five other responses and an abstention on r2.
    plan = make(b.RetentionInput(("x",) * 16, 1))
    fa = frozen_archive
    with (
        patch.object(fa, "response_sha256", wraps=fa.response_sha256) as response,
        patch.object(fa, "text_sha256", wraps=fa.text_sha256) as text,
        patch.object(fa, "_annotation_record", wraps=fa._annotation_record) as note,
    ):
        b.validate_bindings(ARCHIVE, plan)
    assert [c.args[0].identifier for c in response.call_args_list] == ["r1"]
    text.assert_not_called()
    # All three are serialized for the archive. Only the two on r1 are
    # encoded again for their individual pins, once each across bindings.
    encoded = sorted(c.args[0].identifier for c in note.call_args_list)
    assert encoded == ["a1", "a1", "a2", "a2", "a3"]


def test_uncited_response_still_changes_the_required_archive_pin():
    plan = make(b.RetentionInput(("x",), 1))
    responses = tuple(replace(r, text="changed") if r.identifier == "r3" else r
                      for r in ARCHIVE.responses)
    with pytest.raises(ValueError, match="archive pin"):
        b.validate_bindings(replace(ARCHIVE, responses=responses), plan)


def test_binding_check_serializes_the_archive_once():
    plan = make(b.RetentionInput(("x",), 1))
    with patch.object(frozen_archive, "_archive_chunks", wraps=frozen_archive._archive_chunks) as chunks:
        b.validate_bindings(ARCHIVE, plan)
        chunks.assert_called_once_with(ARCHIVE)


def test_stale_archive_stops_before_the_response_inventory():
    plan = make(b.RetentionInput(("x",), 1))
    # Either part of the archive reference can be stale.
    with patch.object(frozen_archive, "response_sha256") as response_pin:
        for stale in (replace(plan.archive, identifier="other"), replace(plan.archive, sha256="0" * 64)):
            with pytest.raises(ValueError, match="archive pin"):
                b.validate_bindings(ARCHIVE, replace(plan, archive=stale))
        response_pin.assert_not_called()


def test_report_bytes_are_hashed_once_for_all_reviews():
    plan = make(b.RetentionInput(("x",), 1))
    result = b.measure(ARCHIVE, plan, (review(plan),))
    accept = b.Review("r1", result.report_sha256, b.Disposition.ACCEPT, "accept")
    dissent = b.Review("r2", result.report_sha256, b.Disposition.DISPUTE, "dispute")
    with patch.object(b, "sha256", wraps=b.sha256) as digest:
        assert b.attach_report_reviews(result, (accept, dissent)) == (result, (accept, dissent))
        digest.assert_called_once_with(result.report_bytes)
    with pytest.raises(ValueError, match="stale"):
        b.attach_report_reviews(result, (accept, replace(dissent, target_sha256="0" * 64)))

"""Offline format tests using synthetic reports from each existing instrument."""
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from calibration.epistemic_circularity import circularity as circ
from calibration.temporal_metrology import temporal
from calibration.counterfactual_coherence import coherence as cf
from calibration.epistemic_observatory.report import (
    EvidenceClass, InputArtifact, Provenance, canonical_bytes, envelope, report_sha256,
)


SCHEMA = json.loads((Path(__file__).resolve().parents[1] /
                     "calibration/epistemic_observatory/report.schema.json").read_text())
VALIDATOR = Draft202012Validator(SCHEMA)
PROVENANCE = Provenance("synthetic author", EvidenceClass.SYNTHETIC, "a" * 40,
                        (InputArtifact("z", None), InputArtifact("a", "b" * 64)),
                        model_version="example")


def graph():
    return circ.Graph(
        (circ.Node("a", circ.Kind.CLAIM), circ.Node("b", circ.Kind.CLAIM)),
        (circ.Edge("a", "b", circ.Relation.DEPENDS_ON),
         circ.Edge("b", "a", circ.Relation.DEPENDS_ON),
         circ.Edge("b", "missing", circ.Relation.DEPENDS_ON),
         circ.Edge("a", "b", circ.Relation.CONTRADICTS)),
    )


def comparisons(first="x", second="y"):
    plan = cf.Plan((cf.Expectation("e", "a", "b", "label-only", "q", cf.Relation.INVARIANT),))
    a = cf.Snapshot("a", (cf.Observation("1", "q", "s", first),
                          cf.Observation("2", "q", "s", second),
                          cf.Observation("3", "q", "s", None)))
    return cf.audit(plan, (a,))


@pytest.mark.parametrize("report,instrument", [
    (circ.analyze(graph()), "epistemic-circularity"),
    (temporal.measure_retention(tuple("00110"), 1), "boundary-retention"),
    (temporal.measure_motif((graph(), None, graph()), ("a", "b"), 1), "motif-persistence"),
    (comparisons(), "counterfactual-coherence"),
])
def test_all_instrument_envelopes_validate_and_digest(report, instrument):
    Draft202012Validator.check_schema(SCHEMA)
    encoded = canonical_bytes(report, PROVENANCE)
    data = json.loads(encoded)
    VALIDATOR.validate(data)
    assert data["instrument"] == {"id": instrument, "version": "0.1"}
    assert data["schema_version"] == "0.1.0"
    assert data["scope"] == "descriptive-offline"
    assert data["provenance"]["evidence_class"] == "synthetic"
    assert data == envelope(report, PROVENANCE)
    assert report_sha256(report, PROVENANCE) == sha256(encoded).hexdigest()
    assert len(data["limitations"]) >= 3


def test_circle_preserves_unresolved_and_contradiction():
    payload = envelope(circ.analyze(graph()), PROVENANCE)["payload"]
    assert payload["cycles"][0]["members"] == ["a", "b"]
    assert payload["unresolved_edges"] == [
        {"origin": "b", "target": "missing", "relation": "depends-on"}]
    assert payload["declared_contradictions"] == [["a", "b"]]
    assert payload["cycles"][0]["declared_sources"] == []


def test_retention_zero_is_distinct_from_undefined():
    zero = envelope(temporal.measure_retention(tuple("00110"), 1), PROVENANCE)["payload"]
    undefined = envelope(temporal.measure_retention(tuple("aaa"), 1), PROVENANCE)["payload"]
    assert zero["boundary_retention"] == 0.0
    assert undefined["boundary_retention"] is None
    assert undefined["status"] == "zero-source-entropy"
    assert undefined["uncertainty"] == "not-estimated"


def test_exact_fraction_and_unknown_are_preserved():
    report = temporal.measure_motif((graph(), None, graph(),
                                    circ.Graph(graph().nodes, ())), ("a", "b"), 1)
    payload = envelope(report, PROVENANCE)["payload"]
    assert payload["occupancy"] == {"numerator": 2, "denominator": 3}
    assert payload["endpoint_persistence"] == {"numerator": 0, "denominator": 1}
    assert payload["observations"] == [True, None, True, False]
    assert payload["missing_pairs"] == 2


def test_conflict_and_abstention_survive_encoding():
    payload = envelope(comparisons(), PROVENANCE)["payload"]
    comparison = payload["comparisons"][0]
    assert comparison["outcome"] == "conflicting"
    assert comparison["variant"]["status"] == "missing-snapshot"
    assert comparison["baseline"]["values"] == ["x", "y"]
    assert [o["value"] for o in comparison["baseline"]["observations"]] == ["x", "y", None]
    assert dict(payload["outcome_counts"]) == {
        "matches-expectation": 0, "violates-expectation": 0,
        "unresolved": 0, "conflicting": 1,
    }


def test_order_and_identifier_preservation():
    g = graph()
    reversed_graph = circ.Graph(tuple(reversed(g.nodes)), tuple(reversed(g.edges)))
    alternate = replace(PROVENANCE, input_artifacts=tuple(reversed(PROVENANCE.input_artifacts)))
    assert canonical_bytes(circ.analyze(g), PROVENANCE) == canonical_bytes(
        circ.analyze(reversed_graph), alternate)
    assert report_sha256(circ.analyze(g), PROVENANCE) != report_sha256(
        circ.analyze(g), replace(PROVENANCE, author="other"))


def test_unknown_provenance_and_unicode_are_explicit():
    p = Provenance("Δ", EvidenceClass.UNKNOWN, None, ())
    report = temporal.measure_retention(("α", "β", "α"), 1)
    encoded = canonical_bytes(report, p)
    data = json.loads(encoded)
    VALIDATOR.validate(data)
    assert data["provenance"]["author"] == "Δ"
    assert data["provenance"]["input_artifacts"] == []
    assert data["provenance"]["code_revision"] is None
    assert b"\\u0394" in encoded


@pytest.mark.parametrize("bad", ["\ud800", "\udfff", "\ud83d\ude80"])
def test_surrogate_code_points_in_provenance_are_rejected(bad):
    with pytest.raises(ValueError, match="surrogate"):
        InputArtifact(bad, None)
    with pytest.raises(ValueError, match="surrogate"):
        replace(PROVENANCE, author=bad)


def test_distinct_observations_cannot_become_identical_in_json():
    # These Python strings are distinct but have the same ASCII JSON escapes.
    report = comparisons("\U0001f680", "\ud83d\ude80")
    with pytest.raises(ValueError, match="surrogate"):
        envelope(report, PROVENANCE)


def test_supplementary_characters_and_distinct_spellings_round_trip():
    rocket = json.loads(r'"\ud83d\ude80"')
    artifacts = tuple(InputArtifact(name, None) for name in (rocket, "é", "e\u0301"))
    provenance = replace(PROVENANCE, input_artifacts=artifacts)
    report = comparisons(rocket, "e\u0301")
    data = json.loads(canonical_bytes(report, provenance))
    assert data == envelope(report, provenance)
    assert {a["identifier"] for a in data["provenance"]["input_artifacts"]} == {
        "\U0001f680", "é", "e\u0301",
    }


@pytest.mark.parametrize("bad", ["", "A" * 64, "a" * 63, "a" * 64 + "\n", 123])
def test_invalid_declared_digest(bad):
    with pytest.raises(ValueError):
        InputArtifact("x", bad)


def test_invalid_provenance_and_unknown_report():
    with pytest.raises(ValueError):
        Provenance("x", "recorded", None, ())
    with pytest.raises(ValueError):
        Provenance("x", EvidenceClass.RECORDED, "a" * 39, ())
    with pytest.raises(ValueError):
        Provenance("x", EvidenceClass.RECORDED, None, (InputArtifact("a", None), InputArtifact("a", None)))
    with pytest.raises(ValueError):
        envelope({}, PROVENANCE)
    with pytest.raises(ValueError):
        envelope(circ.analyze(graph()), {})
    with pytest.raises(FrozenInstanceError):
        PROVENANCE.author = "changed"


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_payload_rejected(value):
    report = replace(temporal.measure_retention(tuple("00110"), 1), boundary_retention=value)
    with pytest.raises(ValueError):
        canonical_bytes(report, PROVENANCE)


def test_schema_rejects_unknown_version_scope_instrument_and_payload_fields():
    data = envelope(circ.analyze(graph()), PROVENANCE)
    for key, value in [("schema_version", "1.0"), ("scope", "authority"),
                       ("instrument", {"id": "unknown", "version": "0.1"}),
                       ("payload", {"score": 1})]:
        assert not VALIDATOR.is_valid({**data, key: value})
    assert not VALIDATOR.is_valid({**data, "standing": 1})
    missing = {k: v for k, v in data["payload"].items() if k != "unresolved_edges"}
    assert not VALIDATOR.is_valid({**data, "payload": missing})
    assert not VALIDATOR.is_valid({**data, "payload": {**data["payload"], "score": 1}})


def test_schema_preserves_limitations_and_rejects_untrimmed_provenance():
    data = envelope(circ.analyze(graph()), PROVENANCE)
    assert not VALIDATOR.is_valid({**data, "limitations": ["one", "two"]})
    for author in (" x", "x ", "x\n", ""):
        assert not VALIDATOR.is_valid({
            **data, "provenance": {**data["provenance"], "author": author}
        })


def test_schema_is_deliberately_not_nested_semantic_validation():
    data = envelope(circ.analyze(graph()), PROVENANCE)
    # A shape-only schema cannot establish that the declared cycle data are true.
    assert VALIDATOR.is_valid({**data, "payload": {**data["payload"], "cycles": []}})

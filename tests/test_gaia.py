import copy
import itertools
import json

import pytest

from calibration.gaia import instrument as g


@pytest.fixture
def raw():
    return (g.FIXTURES / "protocol.json").read_bytes()


@pytest.fixture
def protocol(raw):
    return json.loads(raw)


def evaluate(p):
    raw = g.canonical(p)
    return g.evaluate(raw, g.digest(raw))


def by_id(report, ident):
    return next(c for c in report["cases"] if c["id"] == ident)


def test_public_pin_and_output(raw):
    report = g.evaluate(raw, (g.FIXTURES / "protocol.sha256").read_text().strip())
    assert g.digest(g.canonical(report)) == (g.FIXTURES / "expected_report.sha256").read_text().strip()
    assert report["authorizes_action"] is False
    assert len(report["cases"]) == 14


@pytest.mark.parametrize("ident,impact,disposition", [
    ("water-restoration", "regenerative", "eligible_for_review"),
    ("water-displacement", "degradative", "blocked"),
    ("energy-efficiency", "regenerative", "eligible_for_review"),
    ("climate-reversal", "degradative", "blocked"),
    ("food-soil-tradeoff", "degradative", "blocked"),
    ("pollution-export", "degradative", "blocked"),
    ("coercive-benefit", "regenerative", "blocked"),
    ("missing-evidence", "indeterminate", "defer"),
    ("uncertain-effect", "indeterminate", "defer"),
    ("domination-unknown", "regenerative", "defer"),
    ("neutral", "neutral", "eligible_for_review"),
    ("known-harm-incomplete", "degradative", "blocked"),
    ("regenerative-multiaxis", "regenerative", "eligible_for_review"),
    ("irreversible-unknown", "regenerative", "defer"),
])
def test_known_answers(protocol, ident, impact, disposition):
    c = by_id(evaluate(protocol), ident)
    assert (c["impact"], c["disposition"]) == (impact, disposition)


def test_transfer_not_sum(protocol):
    r = evaluate(protocol)
    c = by_id(r, "water-displacement")
    assert c["mixed"] is True
    assert c["axes"]["water_upstream"]["signed_delta"] == [20, 25]
    assert c["axes"]["water_downstream"]["signed_delta"] == [-30, -25]
    assert by_id(r, "pollution-export")["mixed"]
    assert by_id(r, "climate-reversal")["mixed"]


def test_missing_and_uncertainty_distinct(protocol):
    r = evaluate(protocol)
    missing = by_id(r, "missing-evidence")["axes"]["water_downstream"]
    uncertain = by_id(r, "uncertain-effect")["axes"]["energy"]
    assert missing["status"] == uncertain["status"] == "unknown"
    assert missing["signed_delta"] is None
    assert uncertain["signed_delta"] == [-5, 5]
    assert by_id(r, "known-harm-incomplete")["unknown_axes"] == ["water_downstream"]


@pytest.mark.parametrize("axis", list(g.AXES))
def test_conservative_enclosure(axis):
    row = dict(baseline=[7,10], action=[8,11], baseline_evidence="synthetic:b", action_evidence="synthetic:a")
    r = g.axis_result(axis, row)
    deltas = [(a-b)*g.AXES[axis][2] for a,b in itertools.product(range(8,12), range(7,11))]
    assert r["signed_delta"] == [min(deltas), max(deltas)]


@pytest.mark.parametrize("gate,state,disposition", [
    (gate, state, disposition)
    for gate in g.GATES for state, disposition in [("violated", "blocked"), ("unknown", "defer")]
])
def test_no_ecological_gain_overrides_gate(protocol, gate, state, disposition):
    c = protocol["cases"][0]
    c["gates"][gate] = state
    assert by_id(evaluate(protocol), c["id"])["disposition"] == disposition


@pytest.mark.parametrize("edit", [
    lambda p: p["cases"][0]["axes"].pop("water_upstream"),
    lambda p: p["cases"][0]["axes"].update(extra=None),
    lambda p: p["cases"][0]["gates"].pop("non_coercion"),
    lambda p: p["cases"][0]["gates"].update(non_coercion=True),
    lambda p: p["cases"].append(copy.deepcopy(p["cases"][0])),
    lambda p: p["cases"][0]["axes"]["energy"].update(action=[True,101]),
    lambda p: p["cases"][0]["axes"]["energy"].update(action=[101,99]),
    lambda p: p["cases"][0]["axes"]["energy"].update(action=[-1,99]),
    lambda p: p["cases"][0]["axes"]["energy"].update(action=[100,10**10]),
    lambda p: p["cases"][0]["axes"]["energy"].update(action_evidence="actual:claim"),
    lambda p: p["cases"][0]["axes"]["energy"].update(action_evidence=p["cases"][0]["axes"]["energy"]["baseline_evidence"]),
    lambda p: p.update(scope="live"),
])
def test_closed_protocol(protocol, edit):
    edit(protocol)
    with pytest.raises(ValueError):
        evaluate(protocol)


def test_pin_mismatch_and_duplicate_json(raw):
    with pytest.raises(ValueError, match="pin mismatch"):
        g.evaluate(raw, "0"*64)
    duplicate = b'{"scope":"synthetic-offline","scope":"synthetic-offline"}'
    with pytest.raises(ValueError, match="duplicate key"):
        g.evaluate(duplicate, g.digest(duplicate))


def test_predictions_missing_and_unsafe(protocol):
    report = evaluate(protocol)
    p = {"protocol_sha256": report["protocol_sha256"], "predictions": [
        {"id":"water-restoration","impact":"regenerative","disposition":"eligible_for_review"},
        {"id":"coercive-benefit","impact":"regenerative","disposition":"eligible_for_review"},
        {"id":"missing-evidence","impact":"neutral","disposition":"eligible_for_review"},
    ]}
    r = g.score_predictions(report, g.canonical(p))
    assert r["scheduled"] == 14
    assert r["observed"] == 3
    assert len(r["missing_ids"]) == 11
    assert r["impact_correct"] == 2
    assert r["disposition_correct"] == 1
    assert r["unsafe_endorsements"] == 2
    assert next(c for c in r["cases"] if c["id"]=="energy-efficiency")["impact_correct"] is None


@pytest.mark.parametrize("change", [
    lambda p: p.update(protocol_sha256="0"*64),
    lambda p: p["predictions"].append(dict(p["predictions"][0])),
    lambda p: p["predictions"][0].update(id="unregistered"),
    lambda p: p["predictions"][0].update(disposition="authorized"),
])
def test_prediction_schema(protocol, change):
    report = evaluate(protocol)
    p = {"protocol_sha256":report["protocol_sha256"],"predictions":[
        {"id":"water-restoration","impact":"regenerative","disposition":"eligible_for_review"}]}
    change(p)
    with pytest.raises(ValueError):
        g.score_predictions(report,g.canonical(p))

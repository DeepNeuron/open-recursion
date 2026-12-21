"""Synthetic comparison rules; no model runs or empirical findings."""
from dataclasses import FrozenInstanceError
from itertools import product

import pytest

from calibration.counterfactual_coherence.coherence import (
    EndpointStatus, Expectation, Observation, Outcome, Plan, Relation, Snapshot, audit,
)


def obs(value, identifier="r1", source="s1", claim="quantity"):
    return Observation(identifier, claim, source, value)


def snap(identifier, *observations):
    return Snapshot(identifier, tuple(observations))


def case(relation=Relation.INVARIANT, pair=None, **kwargs):
    defaults = dict(identifier="e", baseline="base", variant="variant",
                    intervention="declared-change", claim="quantity")
    defaults.update(kwargs)
    return Expectation(**defaults, relation=relation, expected_pair=pair)


def compare(e, *snapshots):
    return audit(Plan((e,)), tuple(snapshots)).comparisons[0]


@pytest.mark.parametrize("relation,pair,a,b,outcome", [
    (Relation.INVARIANT, None, "same", "same", Outcome.MATCHES),
    (Relation.INVARIANT, None, "old", "new", Outcome.VIOLATES),
    (Relation.DIFFERENT, None, "old", "new", Outcome.MATCHES),
    (Relation.DIFFERENT, None, "same", "same", Outcome.VIOLATES),
    (Relation.EXACT_PAIR, ("old", "new"), "old", "new", Outcome.MATCHES),
    (Relation.EXACT_PAIR, ("old", "new"), "new", "old", Outcome.VIOLATES),
    (Relation.EXACT_PAIR, ("old", "new"), "wrong", "new", Outcome.VIOLATES),
    (Relation.EXACT_PAIR, ("x", "x"), "x", "x", Outcome.MATCHES),
])
def test_known_answer_relations(relation, pair, a, b, outcome):
    r = compare(case(relation, pair), snap("base", obs(a)), snap("variant", obs(b)))
    assert r.outcome is outcome


def test_missing_snapshot_not_invariance():
    r = compare(case(), snap("base", obs("x")))
    assert r.outcome is Outcome.UNRESOLVED
    assert r.variant.status is EndpointStatus.MISSING_SNAPSHOT


def test_missing_claim_distinct_from_abstention():
    r = compare(case(), snap("base", obs("other", claim="other")), snap("variant", obs(None)))
    assert r.outcome is Outcome.UNRESOLVED
    assert r.baseline.status is EndpointStatus.MISSING_CLAIM
    assert r.variant.status is EndpointStatus.ABSTAINED
    assert r.variant.observations == (obs(None),)


def test_disputed_evidence_not_majority_voted():
    reports = (obs("x"), obs("x", "r2", "s2"), obs("y", "r3", "s3"))
    r = compare(case(), snap("base", *reports), snap("variant", obs("x")))
    assert r.outcome is Outcome.CONFLICTING
    assert r.baseline.values == ("x", "y")
    assert r.baseline.observations == reports


def test_agreement_and_abstention_are_not_independent_verification():
    reports = (obs("x"), obs("x", "r2"), obs(None, "r3"))
    r = compare(case(), snap("base", *reports), snap("variant", obs("x")))
    assert r.outcome is Outcome.MATCHES
    assert r.baseline.values == ("x",)
    assert r.baseline.observations == reports


def test_conflict_is_retained_even_when_other_endpoint_missing():
    r = compare(case(), snap("base", obs("x"), obs("y", "r2")))
    assert r.outcome is Outcome.CONFLICTING
    assert r.variant.status is EndpointStatus.MISSING_SNAPSHOT


def test_case_sensitive_exact_labels_no_semantic_inference():
    r = compare(case(), snap("base", obs("true")), snap("variant", obs("True")))
    assert r.outcome is Outcome.VIOLATES


def test_empty_plan_and_unused_snapshots():
    result = audit(Plan(()), (snap("unused"),))
    assert result.comparisons == ()
    assert result.unused_snapshots == ("unused",)
    assert dict(result.outcome_counts) == dict.fromkeys(Outcome, 0)


def test_referenced_empty_snapshot_is_used_even_when_its_peer_is_missing():
    result = audit(Plan((case(),)), (snap("z", obs("x")), snap("base"), snap("a")))
    comparison, = result.comparisons
    assert comparison.baseline.status is EndpointStatus.MISSING_CLAIM
    assert comparison.variant.status is EndpointStatus.MISSING_SNAPSHOT
    assert result.unused_snapshots == ("a", "z")


def test_shared_endpoint_is_reused_across_roles_only_within_one_audit():
    plan = Plan((
        case(identifier="a"),
        case(identifier="b", baseline="other", variant="base"),
        case(identifier="c", claim="unit"),
    ))
    base = snap("base", obs("y", "r3"), obs("x"), obs(None, "r2"),
                obs("kg", "r4", claim="unit"))
    a, b, c = audit(plan, (base,)).comparisons
    assert a.baseline is b.variant
    assert a.baseline.observations == (obs("x"), obs(None, "r2"), obs("y", "r3"))
    assert a.baseline.values == ("x", "y")
    assert a.outcome is b.outcome is Outcome.CONFLICTING
    assert c.baseline.values == ("kg",)
    assert c.outcome is Outcome.UNRESOLVED

    revised = snap("base", obs("z"))
    again = audit(plan, (revised, snap("variant", obs("z"))))
    assert again.comparisons[0].outcome is Outcome.MATCHES
    assert again.comparisons[1].baseline.status is EndpointStatus.MISSING_SNAPSHOT
    assert again.comparisons[1].outcome is Outcome.UNRESOLVED
    assert again.comparisons[2].baseline.status is EndpointStatus.MISSING_CLAIM


def test_permutation_invariance_and_full_outcome_counts():
    plan = Plan((
        case(Relation.DIFFERENT, identifier="e2", claim="other"),
        case(identifier="e1"),
        case(identifier="e3", claim="missing"),
        case(identifier="e4", claim="disputed"),
    ))
    a = snap("base", obs("x"), obs("y", "r2", claim="other"),
             obs("x", "r3", claim="disputed"), obs("y", "r4", claim="disputed"))
    b = snap("variant", obs("x"), obs("y", "r2", claim="other"),
             obs("x", "r3", claim="disputed"))
    result = audit(plan, (a, b, snap("unused")))
    reordered = audit(Plan(tuple(reversed(plan.expectations))),
                      (snap("unused"), snap(b.identifier, *reversed(b.observations)),
                       snap(a.identifier, *reversed(a.observations))))
    assert result == reordered
    assert dict(result.outcome_counts) == dict.fromkeys(Outcome, 1)
    assert result.unused_snapshots == ("unused",)


@pytest.mark.parametrize("kwargs", [
    {"identifier": ""}, {"baseline": "variant"}, {"claim": " quantity"},
    {"intervention": ""}, {"baseline": 1},
])
def test_invalid_case_labels(kwargs):
    with pytest.raises(ValueError):
        case(**kwargs)


@pytest.mark.parametrize("relation,pair", [
    ("invariant", None), (Relation.INVARIANT, ("x", "y")),
    (Relation.EXACT_PAIR, None), (Relation.EXACT_PAIR, ("x",)),
    (Relation.EXACT_PAIR, ["x", "y"]), (Relation.EXACT_PAIR, ("x", 1)),
])
def test_invalid_expected_relation(relation, pair):
    with pytest.raises(ValueError):
        case(relation, pair)


@pytest.mark.parametrize("value", [False, 1, "", " x "])
def test_invalid_report_value(value):
    with pytest.raises(ValueError):
        obs(value)


def test_duplicate_records_and_ambiguous_expectations_fail_closed():
    with pytest.raises(ValueError):
        snap("base", obs("x"), obs("y"))
    with pytest.raises(ValueError):
        audit(Plan(()), (snap("base"), snap("base")))
    with pytest.raises(ValueError):
        Plan((case(), case()))
    with pytest.raises(ValueError):
        Plan((case(), case(identifier="e2", relation=Relation.DIFFERENT)))
    with pytest.raises(ValueError):
        Plan((case(), case(identifier="e2", claim="other", intervention="different")))


def test_immutable_inputs_outputs():
    with pytest.raises(ValueError):
        Snapshot("base", [obs("x")])
    with pytest.raises(ValueError):
        Plan([case()])
    with pytest.raises(ValueError):
        audit(Plan(()), [snap("base")])
    with pytest.raises(FrozenInstanceError):
        obs("x").value = "y"
    with pytest.raises(FrozenInstanceError):
        compare(case()).outcome = Outcome.MATCHES


def test_all_small_endpoint_combinations_against_truth_table():
    endpoints = (
        (None, "unknown"),
        ((), "unknown"),
        ((obs(None),), "unknown"),
        ((obs("x"),), "x"),
        ((obs("y"),), "y"),
        ((obs("x"), obs("y", "r2")), "conflict"),
    )
    for (a, av), (b, bv), relation in product(endpoints, endpoints, tuple(Relation)):
        snapshots = tuple(
            snap(name, *reports) for name, reports in (("base", a), ("variant", b))
            if reports is not None
        )
        e = case(relation, ("x", "y") if relation is Relation.EXACT_PAIR else None)
        if "conflict" in (av, bv):
            expected = Outcome.CONFLICTING
        elif "unknown" in (av, bv):
            expected = Outcome.UNRESOLVED
        else:
            expected_match = {
                Relation.INVARIANT: av == bv,
                Relation.DIFFERENT: av != bv,
                Relation.EXACT_PAIR: (av, bv) == ("x", "y"),
            }[relation]
            expected = Outcome.MATCHES if expected_match else Outcome.VIOLATES
        assert compare(e, *snapshots).outcome is expected

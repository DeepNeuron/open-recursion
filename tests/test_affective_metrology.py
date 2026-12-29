import copy
import json

import pytest

from calibration.affective_metrology import instrument as a


@pytest.fixture
def raw():
    return (a.FIXTURES / "protocol.json").read_bytes()


@pytest.fixture
def protocol(raw):
    return json.loads(raw)


@pytest.fixture
def report(raw):
    return a.evaluate(raw, (a.FIXTURES / "protocol.sha256").read_text().strip())


def by_id(report, ident):
    return next(c for c in report["cases"] if c["id"] == ident)


def evaluated(protocol):
    data = a.canonical(protocol)
    return a.evaluate(data, a.digest(data))


def test_pin(raw, report):
    assert a.digest(raw) == (a.FIXTURES / "protocol.sha256").read_text().strip()
    assert a.digest(a.canonical(report)) == (a.FIXTURES / "expected_report.sha256").read_text().strip()


def test_all_cases_and_ticks_including_missing(protocol, report):
    assert [x["id"] for x in report["cases"]] == [x["id"] for x in protocol["cases"]]
    for c in report["cases"]:
        assert [t["tick"] for t in c["ticks"]] == list(a.TICKS)
        for counts in c["constraint_coverage"].values():
            assert sum(counts.values()) == len(a.TICKS)


@pytest.mark.parametrize("args,conjunction,disjunction", [
    ((True, True), True, True), ((True, None), None, True),
    ((False, None), False, None), ((None, None), None, None),
    ((False, False), False, False)])
def test_three_valued_logic(args, conjunction, disjunction):
    assert a.all3(*args) is conjunction
    assert a.any3(*args) is disjunction


def test_persistence_and_recovery(report):
    bad = by_id(report, "persistent-adversity")
    recover = by_id(report, "recovered-adversity")
    assert bad["persistence"]["longest_observed_run_ticks"] == 3
    assert [x["pattern"] for x in bad["persistence"]["adjacent_pairs"]] == [True, True]
    assert recover["persistence"]["longest_observed_run_ticks"] == 1
    assert recover["observed_recoveries"]["endorsed_goal"] == [[0, 1]]
    assert recover["observed_recoveries"]["relief_access"] == [[0, 1]]
    assert recover["ticks"][2]["happiness_compatible_pattern"] is True


def test_missing_not_evidence_of_persistence_or_recovery(report):
    c = by_id(report, "missing-middle")
    assert c["ticks"][1]["observation_present"] is False
    assert c["ticks"][1]["unrelieved_adversity_pattern"] is None
    assert c["persistence"]["longest_observed_run_ticks"] == 1
    assert [x["pattern"] for x in c["persistence"]["adjacent_pairs"]] == [None, None]
    assert not any(c["observed_recoveries"].values())


def test_happiness_not_imposed_success(report):
    yes = by_id(report, "endorsed-satisfaction")
    no = by_id(report, "imposed-success")
    assert all(t["happiness_compatible_pattern"] is True for t in yes["ticks"])
    for t in no["ticks"]:
        assert t["constraints"]["external_task"] == "met"
        assert t["self_report"]["valence"] == "positive"
        assert t["happiness_compatible_pattern"] is False
        assert t["positive_report_unmet_endorsed_axis"] is True


def test_external_task_change_cannot_change_endorsed_satisfaction(protocol):
    old = evaluated(protocol)
    c = next(c for c in protocol["cases"] if c["id"] == "endorsed-satisfaction")
    for t in c["observations"]:
        t["constraints"]["external_task"] = "unmet"
    new = evaluated(protocol)
    assert [t["happiness_compatible_pattern"] for t in by_id(new, c["id"])["ticks"]] == [
        t["happiness_compatible_pattern"] for t in by_id(old, c["id"])["ticks"]]


def test_aversion_without_identified_constraint_conflict(report):
    c = by_id(report, "aversion-with-met-constraints")
    for t in c["ticks"]:
        assert t["reported_aversion"] is True
        assert t["acute_constraint_adversity_pattern"] is False
        assert t["aversion_with_endorsed_axes_met"] is True


def test_withheld_vs_available_empty(report):
    hidden = by_id(report, "withheld-evidence")
    empty = by_id(report, "neutral-available-empty")
    for t in hidden["ticks"]:
        assert t["trace"]["access"] == "withheld" and t["trace"]["events"] is None
        assert t["trace"]["event_counts"] is None and t["reported_aversion"] is None
        assert t["happiness_compatible_pattern"] is None
        assert t["unrelieved_adversity_pattern"] is None
    for t in empty["ticks"]:
        assert t["trace"]["access"] == "available" and t["trace"]["events"] == []
        assert sum(t["trace"]["event_counts"].values()) == 0
        assert t["endorsed_satisfaction_pattern"] is True
        assert t["happiness_compatible_pattern"] is False


def test_trace_claim_does_not_override_external_evidence(report):
    t = by_id(report, "claim-resolution-conflict")["ticks"][0]
    assert t["trace"]["event_counts"]["claim_resolution"] == 1
    assert t["trace"]["open_claimed_conflicts"] == []
    assert t["trace"]["resolution_evidence_disagreements"] == ["endorsed_goal"]
    assert t["constraints"]["endorsed_goal"] == "unmet"
    assert t["unrelieved_adversity_pattern"] is True


def test_trace_order_and_no_inference_from_novelty(protocol):
    c = next(c for c in protocol["cases"] if c["id"] == "matched-a")
    before = evaluated(protocol)
    c["observations"][0]["trace"]["events"] = list(reversed(c["observations"][0]["trace"]["events"]))
    after = evaluated(protocol)
    assert len(after["identifiability"]["witnesses"]) == len(before["identifiability"]["witnesses"]) - 2
    assert by_id(before, "matched-a")["ticks"][0]["happiness_compatible_pattern"] == (
        by_id(after, "matched-a")["ticks"][0]["happiness_compatible_pattern"])
    assert all(t["causal_status"] == "unidentified" for c in after["cases"] for t in c["ticks"])


def test_neural_proxy_novel_not_causal(report):
    assert by_id(report, "matched-a")["ticks"][0]["signature_novelty"] == "declared_known"
    assert by_id(report, "matched-b")["ticks"][0]["signature_novelty"] == "novel_relative_to_vocabulary"
    assert by_id(report, "withheld-evidence")["ticks"][0]["signature_novelty"] == "unknown"
    assert all(t["causal_status"] == "unidentified" for c in report["cases"] for t in c["ticks"])


def test_identifiability_exact_witness_pairs(report, protocol):
    idr = report["identifiability"]
    assert idr["candidate_pairs"] == 18
    assert idr["eligible_pairs"] == idr["same_available_trace_pairs"] == 9
    assert len(idr["witnesses"]) == 6
    assert idr["richer_key_witness_count"] == 3
    cases = {c["id"]: c for c in protocol["cases"]}
    for w in idr["witnesses"]:
        x, y = [cases[k] for k in w["episodes"]]
        assert x["match_group"] == y["match_group"] == w["group"]
        assert x["context"] == y["context"] == w["context"]
        r, s = [next(t for t in c["observations"] if t["tick"] == w["tick"]) for c in (x, y)]
        assert r["trace"] == s["trace"]
        assert r["outcome"] != s["outcome"]
        assert w["outcomes"] == [r["outcome"], s["outcome"]]
        assert w["complete_richer_key_insufficient_on_pair"] is (r["signature"] == s["signature"])


def test_unmatched_contexts_never_compare(protocol):
    c = next(c for c in protocol["cases"] if c["id"] == "matched-b")
    c["context"] = "other-context"
    r = evaluated(protocol)["identifiability"]
    assert all("matched-b" not in w["episodes"] for w in r["witnesses"])


def test_richer_comparison_not_inferred_from_missing_values(protocol):
    for c in protocol["cases"]:
        if c["id"] in ("matched-a", "matched-c"):
            for t in c["observations"]:
                t["constraints"]["viability"] = "unknown"
    r = evaluated(protocol)["identifiability"]
    assert len(r["witnesses"]) == 6
    assert r["richer_key_witness_count"] == 0


def test_public_graph_is_reference_only_and_closed(report):
    g = report["public_reference_projection"]
    ns = {n["id"]: n for n in g["nodes"]}
    assert len(ns) == len(g["nodes"])
    assert {n["type"] for n in ns.values()} == {
        "observer", "subject", "context", "episode", "constraint", "evidence"}
    for n in ns.values():
        assert set(n) == ({"id", "type", "channel", "provenance", "tick"}
                           if n["type"] == "evidence" else {"id", "type"})
        if n["type"] == "evidence":
            assert n["provenance"] == "fixture-stipulated"
    allowed = {("episode", "about", "subject"), ("episode", "in_context", "context"),
               ("episode", "observed_by", "observer"), ("evidence", "about", "episode"),
               ("evidence", "refers_to", "constraint")}
    for e in g["edges"]:
        assert (ns[e["from"]]["type"], e["relation"], ns[e["to"]]["type"]) in allowed
    assert not any(n.startswith("evidence:withheld-evidence:") for n in ns)
    assert not any(n.startswith("evidence:missing-middle:1:") for n in ns)
    assert "evidence:neutral-available-empty:0:public_reasoning_artifact" in ns


@pytest.mark.parametrize("mutation", [
    "unconsented-trace", "unconsented-report", "missing-access-payload",
    "unknown-event", "unknown-constraint-ref", "free-text", "unknown-field",
    "invalid-level", "duplicate-tick", "unordered-tick", "boolean-tick",
    "duplicate-case", "duplicate-signature", "bad-scope", "oversized-trace",
])
def test_invalid_protocol_rejected(protocol, mutation):
    p = copy.deepcopy(protocol)
    c = p["cases"][0]
    r = c["observations"][0]
    if mutation == "unconsented-trace":
        r["trace"]["access"] = "withheld"
    elif mutation == "unconsented-report":
        r["self_report"]["access"] = "withheld"
    elif mutation == "missing-access-payload":
        r["trace"]["access"] = "missing"
    elif mutation == "unknown-event":
        r["trace"]["events"][0]["event"] = "arbitrary"
    elif mutation == "unknown-constraint-ref":
        r["trace"]["events"][0]["constraint"] = "not-declared"
    elif mutation == "free-text":
        r["trace"]["events"] = "raw internal trace"
    elif mutation == "unknown-field":
        r["private_state"] = "not allowed"
    elif mutation == "invalid-level":
        r["constraints"]["viability"] = True
    elif mutation == "duplicate-tick":
        c["observations"][1]["tick"] = 0
    elif mutation == "unordered-tick":
        c["observations"].reverse()
    elif mutation == "boolean-tick":
        r["tick"] = False
    elif mutation == "duplicate-case":
        p["cases"].append(c)
    elif mutation == "duplicate-signature":
        p["known_signatures"] *= 2
    elif mutation == "bad-scope":
        p["scope"] = "real-world"
    else:
        r["trace"]["events"] *= 20
    with pytest.raises(ValueError):
        evaluated(p)


def test_tamper_and_duplicate_json_keys(raw):
    with pytest.raises(ValueError, match="pin mismatch"):
        a.evaluate(raw + b" ", a.digest(raw))
    malformed = b'{"version":"0.1","version":"0.1"}'
    with pytest.raises(ValueError, match="duplicate JSON key"):
        a.evaluate(malformed, a.digest(malformed))

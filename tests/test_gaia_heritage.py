import copy
import json

import pytest

from calibration.gaia import instrument as g
from calibration.gaia.heritage import instrument as h


@pytest.fixture
def raw():
    return (h.FIXTURES/"protocol.json").read_bytes()


@pytest.fixture
def protocol(raw):
    return json.loads(raw)


def evaluate(p):
    data=g.canonical(p)
    return h.evaluate(data,g.digest(data))


def by_id(r,ident):
    return next(c for c in r["cases"] if c["id"]==ident)


def case(p,ident):
    return next(c for c in p["cases"] if c["id"]==ident)


def test_pins(raw):
    r=h.evaluate(raw,(h.FIXTURES/"protocol.sha256").read_text().strip())
    assert g.digest(g.canonical(r))==(h.FIXTURES/"expected_report.sha256").read_text().strip()
    assert r["authorizes_action"] is False
    assert len(r["cases"])==31


@pytest.mark.parametrize("ident,expected",[
    ("preserve-in-place","eligible_for_review"),("fabric-loss-profit","blocked"),
    ("replica-not-restoration","blocked"),("contested-setting-loss","blocked"),
    ("unknown-significance-loss","defer"),("opaque-feature-protected","eligible_for_review"),
    ("opaque-feature-altered","defer"),("known-alteration","defer"),("unknown-fabric","defer"),
    ("route-approved","eligible_for_review"),("route-rejected","blocked"),("route-unknown","defer"),
    ("route-b-isolated","blocked"),("living-practice-lost","blocked"),
    ("voluntary-evolution","eligible_for_review"),("coerced-evolution","blocked"),
    ("evolution-unknown","defer"),("refusal-respected","eligible_for_review"),
    ("voluntary-inspection","eligible_for_review"),("scope-expansion","blocked"),
    ("purpose-expansion","blocked"),("recipient-expansion","blocked"),
    ("expired-grant","blocked"),("revoked-grant","blocked"),("unreviewed-grant","blocked"),
    ("withheld-use","blocked"),("unknown-participation","defer"),("non-domination","blocked"),
    ("omitted-dependency","defer"),("missing-future","defer"),("harm-and-missing","blocked"),
])
def test_known_answers(protocol,ident,expected):
    assert by_id(evaluate(protocol),ident)["disposition"]==expected


def test_distinct_claims_and_no_majority_override(protocol):
    r=evaluate(protocol)
    assert r["claims"]["group_a"]["setting"]=="recognized"
    assert r["claims"]["group_b"]["setting"]=="contested"
    assert ["construction","setting","recognized_feature_loss"] in by_id(r,"contested-setting-loss")["blocked_findings"]


def test_original_identity_not_replica(protocol):
    r=evaluate(protocol)
    c=by_id(r,"replica-not-restoration")
    assert ["operation","fabric","original_loss_cannot_be_erased"] in c["blocked_findings"]
    assert c["original_features_ever_lost"]==["fabric"]
    for ident in ("fabric-loss-profit","replica-not-restoration","non-domination"):
        c=case(protocol,ident)
        c["economic_benefit"]=10**6
        c["replica_count"]=10**6
    assert all(by_id(evaluate(protocol),k)["disposition"]=="blocked"
               for k in ("fabric-loss-profit","replica-not-restoration","non-domination"))


def test_unknown_not_no_value(protocol):
    c=by_id(evaluate(protocol),"unknown-significance-loss")
    assert ["construction","unclassified_feature","unestablished_significance_loss"] in c["unresolved_findings"]
    assert not c["blocked_findings"]


def test_opaque_protected_without_disclosure(protocol):
    r=evaluate(protocol)
    assert r["claims"]["group_a"]["opaque_feature"]=="withheld"
    assert by_id(r,"opaque-feature-protected")["disposition"]=="eligible_for_review"
    assert by_id(r,"opaque-feature-altered")["disposition"]=="defer"


def test_access_is_group_specific(protocol):
    r=evaluate(protocol)
    assert by_id(r,"route-b-isolated")["phases"]["operation"]["group_access"]=={
        "group_a":"supported","group_b":"violated"}
    assert by_id(r,"route-approved")["phases"]["construction"]["group_access"]["group_a"]=="supported"
    assert by_id(r,"route-unknown")["phases"]["construction"]["group_access"]["group_a"]=="unknown"


def test_living_culture_distinct_from_material(protocol):
    c=by_id(evaluate(protocol),"living-practice-lost")
    assert all(v=="intact" for v in c["phases"]["future"]["features"].values())
    assert ["future","group_b","living_practice_continuity_loss"] in c["blocked_findings"]


def test_voluntary_refusal_not_penalty(protocol):
    c=by_id(evaluate(protocol),"refusal-respected")
    assert c["knowledge"]["requests"]
    assert not c["knowledge"]["uses"]
    assert c["knowledge"]["grants"][0]["state"]=="refused"
    assert not c["blocked_findings"] and not c["unresolved_findings"]


def test_scope_expiry_revocation_and_ambiguity(protocol):
    r=evaluate(protocol)
    assert by_id(r,"voluntary-inspection")["knowledge"]["checks"][0]["permitted_in_fixture"] is True
    rev=by_id(r,"revoked-grant")["knowledge"]["checks"][0]
    assert rev["applicable_grants"]==["grant-a","revocation"]
    assert rev["permitted_in_fixture"] is False
    for ident in ("scope-expansion","purpose-expansion","recipient-expansion","expired-grant"):
        assert not by_id(r,ident)["knowledge"]["checks"][0]["applicable_grants"]


def test_grant_interval_boundary(protocol):
    c=case(protocol,"voluntary-inspection")
    c["uses"][0]["epoch"]=2
    assert by_id(evaluate(protocol),c["id"])["disposition"]=="eligible_for_review"
    c["grants"][0]["end"]=1
    assert by_id(evaluate(protocol),c["id"])["disposition"]=="blocked"


def test_missing_never_erases_harm(protocol):
    c=by_id(evaluate(protocol),"harm-and-missing")
    assert c["phases"]["future"] is None
    assert c["blocked_findings"] and c["unresolved_findings"]
    assert c["disposition"]=="blocked"


@pytest.mark.parametrize("gate",h.GATES)
@pytest.mark.parametrize("state,expected",[("violated","blocked"),("unknown","defer")])
def test_all_human_gates(protocol,gate,state,expected):
    c=case(protocol,"preserve-in-place")
    c["gates"][gate]=state
    assert by_id(evaluate(protocol),c["id"])["disposition"]==expected


@pytest.mark.parametrize("change",[
    lambda p:p.update(scope="live"),
    lambda p:p.update(contract="wrong"),
    lambda p:p["cases"][0]["phases"].pop("future"),
    lambda p:p["cases"][0]["phases"]["construction"]["features"].update(fabric=False),
    lambda p:p["cases"][0]["phases"]["operation"]["routes"].update(extra="open"),
    lambda p:p["cases"][0]["gates"].update(non_coercion="approved"),
    lambda p:p["cases"][0].update(economic_benefit=True),
    lambda p:p["cases"][0].update(replica_count=-1),
    lambda p:p["cases"][0].update(omitted_dependencies=["x","x"]),
    lambda p:p["cases"].append(copy.deepcopy(p["cases"][0])),
    lambda p:case(p,"voluntary-inspection")["uses"][0].update(epoch=True),
    lambda p:case(p,"voluntary-inspection")["uses"][0]["scope"].update(holder="group_b"),
    lambda p:case(p,"voluntary-inspection")["grants"][0].update(end=3),
    lambda p:case(p,"voluntary-inspection")["grants"][0].update(start=2,end=1),
    lambda p:case(p,"voluntary-inspection")["grants"].append(copy.deepcopy(case(p,"voluntary-inspection")["grants"][0])),
    lambda p:case(p,"voluntary-inspection")["uses"].append(copy.deepcopy(case(p,"voluntary-inspection")["uses"][0])),
])
def test_closed_protocol(protocol,change):
    change(protocol)
    with pytest.raises(ValueError):
        evaluate(protocol)


def test_review_card_and_pin(protocol,raw):
    r=evaluate(protocol)
    card=h.review_card(r,"contested-setting-loss")
    assert "Disposition: blocked (not authorization)" in card
    assert "group_a/setting: recognized" in card
    assert "group_b/setting: contested" in card
    assert r["protocol_sha256"] in card
    with pytest.raises(ValueError):
        h.review_card(r,"unknown")
    with pytest.raises(ValueError,match="pin mismatch"):
        h.evaluate(raw,"0"*64)

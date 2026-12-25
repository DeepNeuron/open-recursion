import copy
import json
import pytest

from calibration.gaia import instrument as g
from calibration.gaia.datacenter import instrument as d


@pytest.fixture
def raw():
    return (d.FIXTURES/"protocol.json").read_bytes()


@pytest.fixture
def protocol(raw):
    return json.loads(raw)


def evaluate(p):
    raw=g.canonical(p)
    return d.evaluate(raw,g.digest(raw))


def by_id(r,ident):
    return next(c for c in r["cases"] if c["id"]==ident)


def candidate(p,ident):
    return next(c for c in p["cases"] if c["id"]==ident)


def rebind(c):
    # Fixture-only restipulation; not a signature or authenticated approval.
    for r in c["reviews"].values():
        if r:
            r["payload"]["subject_sha256"]=d.subject(c)
            r["sha256"]=g.digest(g.canonical(r["payload"]))


def test_pins(raw):
    report=d.evaluate(raw,(d.FIXTURES/"protocol.sha256").read_text().strip())
    assert g.digest(g.canonical(report))==(d.FIXTURES/"expected_report.sha256").read_text().strip()
    assert report["authorizes_action"] is False
    assert len(report["cases"])==29


@pytest.mark.parametrize("ident,expected",[
    ("matched-new-build","eligible_for_review"),("no-build","defer"),
    ("shared-grid-peak","blocked"),("upstream-water-transfer","blocked"),
    ("local-withdrawal","blocked"),("local-consumption","blocked"),("return-load","blocked"),
    ("false-energy-balance","blocked"),("annual-clean-claim","blocked"),("protected-habitat","blocked"),
    ("estate-capture","blocked"),("food-land-loss","blocked"),("embodied-overrun","blocked"),
    ("waste-double-count","blocked"),("heat-overclaim","blocked"),("demand-rebound","blocked"),
    ("missing-peak","defer"),("unknown-cultural-axis","defer"),("coercive-estate","blocked"),
    ("revoked-consent","defer"),("disputed-sharing","defer"),("stale-review","defer"),
    ("self-review","defer"),("wrong-subject","defer"),("missing-review","defer"),
    ("tampered-review","defer"),("harm-and-unknown","blocked"),
    ("efficient-retrofit","eligible_for_review"),("unmatched-service","defer"),
])
def test_known_answers(protocol,ident,expected):
    assert by_id(evaluate(protocol),ident)["disposition"]==expected


def test_resource_reserves_and_water_displacement(protocol):
    r=evaluate(protocol)
    assert by_id(r,"shared-grid-peak")["findings"]==[["dry-peak","grid_shared_reserve"]]
    assert by_id(r,"upstream-water-transfer")["findings"]==[["wet-offpeak","remote_generation_water"]]
    a=by_id(r,"upstream-water-transfer")["periods"]["wet-offpeak"]
    b=r["baseline"]["periods"]["wet-offpeak"]
    assert a["local_consumption"]<b["local_consumption"]
    assert a["remote_generation_water"]>b["remote_generation_water"]
    assert by_id(r,"local-withdrawal")["findings"]==[["dry-peak","local_withdrawal_allocation"]]
    assert by_id(r,"local-consumption")["findings"]==[["dry-peak","local_consumption_allocation"]]


def test_estate_and_corridor_separate(protocol):
    assert by_id(evaluate(protocol),"estate-capture")["findings"]==[
        ["site","shared_estate_reserve"],["site","shared_corridor_reserve"]]


def test_clean_claim_no_offset(protocol):
    r=evaluate(protocol)
    a=by_id(r,"annual-clean-claim")
    assert a["findings"]==[["dry-peak","time_matched_clean_claim"]]
    assert a["observed_totals"]["operational_carbon"]==r["baseline"]["observed_totals"]["operational_carbon"]


def test_exact_ratio_and_no_build(protocol):
    r=evaluate(protocol)
    assert r["baseline"]["periods"]["wet-offpeak"]["toy_pue_ratio"]==[8,5]
    no=by_id(r,"no-build")
    assert no["service_status"]=="unmet"
    assert no["matched_delta_vs_reuse_baseline"] is None
    assert no["periods"]["wet-offpeak"]["toy_pue_ratio"] is None
    assert no["findings"]==[]


def test_matched_comparison_only(protocol):
    r=evaluate(protocol)
    assert by_id(r,"efficient-retrofit")["matched_delta_vs_reuse_baseline"]["facility_energy"]==-10
    assert by_id(r,"unmatched-service")["matched_delta_vs_reuse_baseline"] is None
    assert by_id(r,"false-energy-balance")["matched_delta_vs_reuse_baseline"] is None
    assert by_id(r,"missing-peak")["matched_delta_vs_reuse_baseline"] is None


def test_no_service_without_it_energy(protocol):
    c=candidate(protocol,"matched-new-build")
    c["periods"]["wet-offpeak"].update(it=0,grid=5)
    rebind(c)
    r=by_id(evaluate(protocol),c["id"])
    assert ["wet-offpeak","service_has_it_energy"] in r["findings"]
    assert r["disposition"]=="blocked"


def test_missing_not_zero_or_pass(protocol):
    r=evaluate(protocol)
    a=by_id(r,"missing-peak")
    assert a["periods"]["dry-peak"] is None
    assert not a["totals_complete"]
    assert a["service_status"]=="unknown"
    assert by_id(r,"harm-and-unknown")["disposition"]=="blocked"


@pytest.mark.parametrize("ident,gate,reason",[
    ("revoked-consent","consent_and_rights","revoked"),
    ("disputed-sharing","shared_infrastructure_agreement","disputed"),
    ("stale-review","independent_evidence_review","stale_or_future"),
    ("self-review","energy_allocation_rights","independence_not_stipulated"),
    ("wrong-subject","water_allocation_rights","scope_mismatch"),
    ("missing-review","estate_and_easement_rights","missing_record"),
    ("tampered-review","non_domination","digest_mismatch"),
])
def test_review_issue(protocol,ident,gate,reason):
    r=by_id(evaluate(protocol),ident)
    assert r["reviews"][gate]["state"]=="unknown"
    assert reason in r["reviews"][gate]["reasons"]


def test_review_binding_to_entire_candidate(protocol):
    c=candidate(protocol,"matched-new-build")
    c["site"]["estate_use"]+=1
    r=by_id(evaluate(protocol),c["id"])
    assert len(r["unknown_gates"])==len(d.GATES)
    assert not r["findings"]
    assert r["disposition"]=="defer"


def test_economic_noncompensation(protocol):
    r=evaluate(protocol)
    for c in protocol["cases"]:
        if c["id"] in ("protected-habitat","coercive-estate","estate-capture"):
            c["economic_benefit"]=10**6
            rebind(c)
            assert by_id(evaluate(protocol),c["id"])["disposition"]==by_id(r,c["id"])["disposition"]=="blocked"


@pytest.mark.parametrize("gate",d.GATES)
@pytest.mark.parametrize("state,expected",[("violated","blocked"),("unknown","defer")])
def test_every_gate_noncompensatory(protocol,gate,state,expected):
    c=candidate(protocol,"efficient-retrofit")
    review=c["reviews"][gate]
    review["payload"]["state"]=state
    review["sha256"]=g.digest(g.canonical(review["payload"]))
    x=by_id(evaluate(protocol),c["id"])
    assert x["disposition"]==expected


def test_human_card_projection(protocol):
    r=evaluate(protocol);card=d.review_card(r,"estate-capture")
    assert "Disposition: blocked (not authorization)" in card
    assert "site/shared_estate_reserve: FAIL" in card
    assert "estate_and_easement_rights: supported" in card
    assert r["protocol_sha256"] in card
    with pytest.raises(ValueError):
        d.review_card(r,"missing-id")


@pytest.mark.parametrize("mutate",[
    lambda p:p.update(scope="live"),
    lambda p:p.update(contract="wrong"),
    lambda p:p["cases"][0]["site"].update(estate_use=True),
    lambda p:p["cases"][0]["site"].update(estate_use=-1),
    lambda p:p["cases"][0]["periods"].pop("dry-peak"),
    lambda p:p["cases"][0]["periods"]["wet-offpeak"].update(extra=0),
    lambda p:p["cases"][0]["periods"]["wet-offpeak"].update(grid=10**7),
    lambda p:p["cases"][0]["reviews"].pop("water_allocation_rights"),
    lambda p:p["cases"][0]["reviews"]["non_domination"]["payload"].update(revoked="false"),
    lambda p:p["cases"][0]["reviews"]["non_domination"]["payload"].update(state="approved"),
    lambda p:p["cases"][0].update(omitted_axes=["x","x"]),
    lambda p:p["cases"].append(copy.deepcopy(p["cases"][0])),
])
def test_closed_protocol(protocol,mutate):
    mutate(protocol)
    with pytest.raises(ValueError):
        evaluate(protocol)


def test_pin_mismatch(raw):
    with pytest.raises(ValueError,match="pin mismatch"):
        d.evaluate(raw,"0"*64)

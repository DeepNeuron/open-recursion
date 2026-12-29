import copy
import json
from fractions import Fraction as Q

import pytest

from calibration.physis import experiment as e, physics, bridge


def data():
    return json.loads((e.FIXTURES/"protocol.json").read_bytes())


def results():
    raw=(e.FIXTURES/"protocol.json").read_bytes()
    return e.evaluate(raw,(e.FIXTURES/"protocol.sha256").read_text().strip())


def test_hash():
    assert e.digest(e.canonical(results()))==(e.FIXTURES/"expected_report.sha256").read_text().strip()


def test_rolling_analytic():
    p=results()["physics"][0]["predictions"][0]
    assert p["regime"]=="rolling_no_slip"
    assert p["position_m"]=="60/7"
    assert p["slip_m"]==p["dissipation_J"]=="0"
    assert Q(p["velocity_m_s"])==Q(p["angular_velocity_rad_s"])*Q("1/2")


def test_slip_analytic():
    p=results()["physics"][1]["predictions"][0]
    assert p["regime"]=="kinetic_slip" and p["position_m"]=="56/5"
    assert Q(p["dissipation_J"])>0 and Q(p["slip_m"])>0


def test_balances():
    for case in results()["physics"]:
        for p in case["predictions"]:
            assert p["energy_residual_J"]==p["linear_impulse_residual_N_s"]==p["angular_impulse_residual_N_m_s"]=="0"


def test_hull_and_limits():
    r={x["id"]:x for x in results()["physics"]}
    assert r["nuisance_hull"]["comparison"]["status"]=="hull_compatible"
    assert r["outside_hull"]["comparison"]["status"]=="outside_finite_hull"
    assert r["flat_limit"]["predictions"][0]["position_m"]=="0"
    assert r["zero_time"]["predictions"][0]["angular_velocity_rad_s"]=="0"


@pytest.mark.parametrize("key,value",[("radius_m","0"),("sin_slope","1/2"),("mu_kinetic","1"),
                                     ("mass_kg",True),("duration_s","-1"),("inertia_ratio","2")])
def test_invalid_physical_parameters(key,value):
    p=data()["physics_cases"][0]["scenarios"][0]
    p[key]=value
    with pytest.raises(ValueError):
        physics.predict(p)


@pytest.mark.parametrize("case,status",[
    ("consistent","intervals_overlap"),("discrepancy","discrepancy_review"),
    ("challenge","challenged"),("withdrawal","withdrawn"),
    ("disagree_but_self_report","disagreed"),("bridge_revision_mismatch","insufficient_comparable_evidence"),
    ("voluntary_preagreement_report","intervals_overlap"),("revised_mapping","intervals_overlap"),
    ("new_report_requires_new_observation","insufficient_comparable_evidence"),("new_proposal_pending","pending")])
def test_dialogue_outcomes(case,status):
    row=next(x for x in results()["bridge"] if x["id"]==case)
    assert row["comparison"]==status
    assert row["interpretation"]=="no_intent_or_standing_inference"
    if status not in ("intervals_overlap","discrepancy_review"):
        assert row["signed_observed_minus_reported_interval"] is None


def test_signed_discrepancy():
    row=results()["bridge"][1]
    assert row["signed_observed_minus_reported_interval"]==["-4","-2"]


def test_withdraw_clears_active_values():
    row=results()["bridge"][3]
    assert row["reported_interval"] is None and row["observed_interval"] is None
    assert all("interval" not in x for x in row["trace"])


def test_dissent_report_without_observation():
    row=results()["bridge"][4]
    assert row["reported_interval"]==["4","5"] and row["observed_interval"] is None


@pytest.mark.parametrize("mutation",["no_agreement","post_withdrawal","wrong_actor","stale_id",
                                      "duplicate_seq","new_proposal_no_consent","reversed_interval"])
def test_invalid_sequence(mutation):
    cases=data()["bridge_cases"]
    events=copy.deepcopy(cases[0]["events"])
    if mutation=="no_agreement":
        del events[1]
        for i,x in enumerate(events,1):x["seq"]=i
    elif mutation=="post_withdrawal":
        events=copy.deepcopy(cases[3]["events"])
        events.append(dict(events[-2],seq=len(events)+1))
    elif mutation=="wrong_actor":events[1]["role"]="observer"
    elif mutation=="stale_id":events[-1]["proposal"]="old"
    elif mutation=="duplicate_seq":events[-1]["seq"]=1
    elif mutation=="new_proposal_no_consent":
        events=copy.deepcopy(cases[-1]["events"])
        events.append(dict(events[-2],seq=len(events)+1,proposal="p2"))
    else:events[-1]["interval"]=["6","3"]
    with pytest.raises(ValueError):
        bridge.evaluate(events)


def test_pin_mismatch():
    raw=(e.FIXTURES/"protocol.json").read_bytes()
    with pytest.raises(ValueError):e.evaluate(raw+b" ",e.digest(raw))

"""GAIA-003: finite passive data-center buildout covenant, not a siting tool."""
import argparse
from pathlib import Path
from fractions import Fraction

from calibration.gaia import instrument as common

FIXTURES = Path(__file__).parent / "fixtures"
CONTRACT = "GAIA-003/v0.1/synthetic"
EPOCH = 2
PERIODS = ("wet-offpeak", "dry-peak")
# All numbers are deliberately invented teaching units; no regulatory thresholds.
CONTEXT = {
    "wet-offpeak": dict(grid_capacity=150, community_grid=45, other_grid=15,
        reserved_grid=15, onsite_capacity=30, clean_allocation=40,
        grid_carbon=2, onsite_carbon=1, grid_water=1, onsite_water=0,
        local_withdrawal=80, local_consumption=55, remote_consumption=65,
        community_water=20, other_water=10, reserved_water=10,
        outfall_pollutant=10, service=100, reliability=950),
    "dry-peak": dict(grid_capacity=130, community_grid=45, other_grid=15,
        reserved_grid=20, onsite_capacity=30, clean_allocation=10,
        grid_carbon=3, onsite_carbon=1, grid_water=1, onsite_water=0,
        local_withdrawal=65, local_consumption=45, remote_consumption=60,
        community_water=20, other_water=10, reserved_water=10,
        outfall_pollutant=8, service=100, reliability=950),
}
ROW_FIELDS = ("it", "cooling", "overhead", "grid", "onsite", "service", "reliability",
              "withdrawal", "return_water", "return_pollutant", "clean_claim",
              "heat_export", "heat_accepted", "heat_receiver_capacity")
SITE_FIELDS = ("estate_use", "corridor_use", "protected_land", "food_land",
               "embodied_carbon", "waste_generated", "waste_reused", "waste_recycled",
               "waste_disposed", "other_pollution")
SITE_LIMITS = {"estate_capacity":100, "community_estate":30, "other_estate":20,
               "corridor_capacity":10, "community_corridor":3, "other_corridor":2,
               "food_land":5, "embodied_carbon":100, "other_pollution":10,
               "operational_carbon":300, "lifecycle_carbon":350,
               "waste_disposed":20}
# Human assessments are separate from machine resource arithmetic.
GATES = (*common.GATES, "water_allocation_rights", "energy_allocation_rights",
         "estate_and_easement_rights", "shared_infrastructure_agreement",
         "community_access_and_redress", "cultural_and_ecological_review",
         "restoration_and_exit_plan", "independent_evidence_review")
REVIEW_FIELDS = ("contract", "subject_sha256", "gate", "state", "applicant",
                 "reviewer", "independence", "observed_epoch", "expires_epoch",
                 "disputed", "revoked")


def integer(x):
    if type(x) is not int or not 0 <= x <= 10**6:
        raise ValueError("expected bounded nonnegative integer")
    return x


def measure(row, fields):
    common.fields(row,fields)
    for x in row.values():
        integer(x)


def subject(case):
    # Includes the entire candidate plan and declared omissions, not the attestations.
    return common.digest(common.canonical({k:v for k,v in case.items() if k != "reviews"}))


def review(gate, record, expected):
    if record is None:
        return {"state":"unknown","reasons":["missing_record"],"record":None}
    common.fields(record, ("payload","sha256"))
    p=record["payload"]
    common.fields(p, REVIEW_FIELDS)
    for k in ("contract","subject_sha256","gate","state","applicant","reviewer","independence"):
        common.nonblank(p[k])
    if p["state"] not in common.STATUS or p["independence"] not in ("synthetic-independent","self","unknown"):
        raise ValueError("invalid review label")
    for k in ("observed_epoch","expires_epoch"):
        integer(p[k])
    for k in ("disputed","revoked"):
        if type(p[k]) is not bool:
            raise ValueError("review flags must be booleans")
    common.nonblank(record["sha256"])
    reasons=[]
    if record["sha256"] != common.digest(common.canonical(p)):
        reasons.append("digest_mismatch")
    if p["subject_sha256"] != expected or p["contract"] != CONTRACT or p["gate"] != gate:
        reasons.append("scope_mismatch")
    if not p["observed_epoch"] <= EPOCH <= p["expires_epoch"]:
        reasons.append("stale_or_future")
    if p["applicant"] == p["reviewer"] or p["independence"] != "synthetic-independent":
        reasons.append("independence_not_stipulated")
    if p["disputed"]:
        reasons.append("disputed")
    if p["revoked"]:
        reasons.append("revoked")
    # A digest alone does not authenticate the author, independence or truth.
    # Untrusted/stale violations are not established violations, but cannot pass.
    state = "unknown" if reasons else p["state"]
    return {"state":state,"reasons":reasons,"record":record}


def ratio(n,d):
    return None if not d else [Fraction(n,d).numerator,Fraction(n,d).denominator]


def period_result(period,row):
    measure(row,ROW_FIELDS)
    c=CONTEXT[period]
    facility=row["it"]+row["cooling"]+row["overhead"]
    consumed=row["withdrawal"]-row["return_water"]
    remote=row["grid"]*c["grid_water"]+row["onsite"]*c["onsite_water"]
    operational=row["grid"]*c["grid_carbon"]+row["onsite"]*c["onsite_carbon"]
    # Shared allocations are gross; certificates never reduce physical grid draw.
    grid_headroom=c["grid_capacity"]-c["community_grid"]-c["other_grid"]-c["reserved_grid"]-row["grid"]
    withdrawal_headroom=c["local_withdrawal"]-c["community_water"]-c["other_water"]-c["reserved_water"]-row["withdrawal"]
    consumption_headroom=c["local_consumption"]-c["community_water"]-c["other_water"]-c["reserved_water"]-consumed
    checks={
        "energy_balance":row["grid"]+row["onsite"]==facility,
        "onsite_capacity":row["onsite"]<=c["onsite_capacity"],
        "grid_shared_reserve":grid_headroom>=0,
        "water_balance":consumed>=0,
        "local_withdrawal_allocation":withdrawal_headroom>=0,
        "local_consumption_allocation":consumption_headroom>=0,
        "remote_generation_water":remote<=c["remote_consumption"],
        "outfall_pollution_load":row["return_pollutant"]<=c["outfall_pollutant"],
        "outfall_load_has_return":row["return_water"]>0 or row["return_pollutant"]==0,
        "time_matched_clean_claim":row["clean_claim"]<=min(c["clean_allocation"],facility),
        "heat_claim_bounded":row["heat_accepted"]<=min(row["heat_export"],row["heat_receiver_capacity"])
                              and row["heat_export"]<=facility,
        "reliability_range":row["reliability"]<=1000,
        "service_has_it_energy":row["service"]==0 or row["it"]>0,
    }
    return {"inputs":row,"context":c,"facility_energy":facility,"local_consumption":consumed,
            "remote_generation_water":remote,"operational_carbon":operational,
            "shared_grid_headroom":grid_headroom,"local_withdrawal_headroom":withdrawal_headroom,
            "local_consumption_headroom":consumption_headroom,
            "toy_pue_ratio":ratio(facility,row["it"]),
            "toy_direct_water_per_it":ratio(consumed,row["it"]) if consumed>=0 else None,
            "accepted_heat":row["heat_accepted"],"checks":checks,
            "service_met":row["service"]>=c["service"] and c["reliability"]<=row["reliability"]<=1000,
            "service_matched":row["service"]==c["service"] and c["reliability"]<=row["reliability"]<=1000}


def candidate_result(case,baseline=None):
    common.fields(case,("id","description","periods","site","reviews","omitted_axes","economic_benefit"))
    common.nonblank(case["id"]); common.nonblank(case["description"])
    integer(case["economic_benefit"])
    common.fields(case["periods"], PERIODS)
    measure(case["site"],SITE_FIELDS)
    common.fields(case["reviews"],GATES)
    if type(case["omitted_axes"]) is not list:
        raise ValueError("omitted_axes must be a list")
    for item in case["omitted_axes"]:
        common.nonblank(item)
    if len(set(case["omitted_axes"]))!=len(case["omitted_axes"]):
        raise ValueError("duplicate omission")
    periods={k:None if case["periods"][k] is None else period_result(k,case["periods"][k]) for k in PERIODS}
    missing=[k for k,p in periods.items() if p is None]
    s=case["site"]; l=SITE_LIMITS
    site_checks={
        "shared_estate_reserve":s["estate_use"]+l["community_estate"]+l["other_estate"]<=l["estate_capacity"],
        "shared_corridor_reserve":s["corridor_use"]+l["community_corridor"]+l["other_corridor"]<=l["corridor_capacity"],
        "protected_land":s["protected_land"]==0,
        "food_land":s["food_land"]<=l["food_land"],
        "embodied_carbon":s["embodied_carbon"]<=l["embodied_carbon"],
        "waste_balance":s["waste_generated"]==s["waste_reused"]+s["waste_recycled"]+s["waste_disposed"],
        "waste_disposal":s["waste_disposed"]<=l["waste_disposed"],
        "other_pollution":s["other_pollution"]<=l["other_pollution"],
    }
    valid_periods=[p for p in periods.values() if p is not None]
    total_keys=("facility_energy","local_consumption","remote_generation_water","operational_carbon","accepted_heat")
    observed={k:sum(p[k] for p in valid_periods) for k in total_keys}
    observed["lifecycle_carbon"]=observed["operational_carbon"]+s["embodied_carbon"]
    # Nonnegative carbon means partial observed exceedance already blocks.
    site_checks["operational_carbon_budget"]=observed["operational_carbon"]<=l["operational_carbon"]
    site_checks["lifecycle_carbon_budget"]=observed["lifecycle_carbon"]<=l["lifecycle_carbon"]
    findings=[[k,n] for k,p in periods.items() if p is not None for n,ok in p["checks"].items() if not ok]
    findings += [["site",n] for n,ok in site_checks.items() if not ok]
    reviews={k:review(k,case["reviews"][k],subject(case)) for k in GATES}
    violated=[k for k,r in reviews.items() if r["state"]=="violated"]
    unknown=[k for k,r in reviews.items() if r["state"]=="unknown"]
    service=("unknown" if missing else "matched" if all(p["service_matched"] for p in valid_periods)
             else "unmatched" if all(p["service_met"] for p in valid_periods) else "unmet")
    disposition=("blocked" if findings or violated else
                 "defer" if missing or case["omitted_axes"] or unknown or service!="matched"
                 else "eligible_for_review")
    # Diagnostic deltas only for matched, complete and physically coherent records.
    # Do not treat more useful work or physically inconsistent ledgers as like-for-like.
    delta=None
    if baseline is not None and service=="matched" and not missing:
        physically_valid=all(p["checks"]["energy_balance"] and p["checks"]["water_balance"]
                             and p["checks"]["reliability_range"] and p["checks"]["service_has_it_energy"]
                             and p["checks"]["outfall_load_has_return"] for p in valid_periods)
        if physically_valid:
            delta={k:observed[k]-baseline["observed_totals"][k] for k in observed}
    return {"id":case["id"],"description":case["description"],"subject_sha256":subject(case),
            "periods":periods,"site":s,"site_checks":site_checks,
            "observed_totals":observed,"totals_complete":not missing,
            "matched_delta_vs_reuse_baseline":delta,"service_status":service,
            "missing_periods":missing,"omitted_axes":case["omitted_axes"],
            "findings":findings,"reviews":reviews,"violated_gates":violated,"unknown_gates":unknown,
            "economic_benefit":case["economic_benefit"],"disposition":disposition}


def evaluate(raw,pin):
    if common.digest(raw)!=pin:
        raise ValueError("protocol pin mismatch")
    p=common.decode(raw)
    common.fields(p,("version","scope","contract","baseline","cases"))
    if p["version"]!="0.1" or p["scope"]!="synthetic-offline" or p["contract"]!=CONTRACT:
        raise ValueError("unsupported protocol")
    baseline=candidate_result(p["baseline"])
    if baseline["disposition"]!="eligible_for_review":
        raise ValueError("invalid teaching baseline")
    if type(p["cases"]) is not list or not p["cases"]:
        raise ValueError("cases required")
    seen={baseline["id"]}; cases=[]
    for c in p["cases"]:
        r=candidate_result(c,baseline)
        if r["id"] in seen:
            raise ValueError("duplicate candidate id")
        seen.add(r["id"]); cases.append(r)
    return {"scope":"synthetic-offline","contract":CONTRACT,"assessment_epoch":EPOCH,
            "protocol_sha256":common.digest(raw),"authorizes_action":False,
            "site_limits":SITE_LIMITS,"baseline":baseline,"cases":cases}


def review_card(report, ident):
    """Human-readable projection of the same machine result; not a certificate."""
    candidates=[report["baseline"],*report["cases"]]
    selected=next((r for r in candidates if r["id"]==ident),None)
    if selected is None:
        raise ValueError("unknown candidate")
    r=selected
    lines=["# GAIA-003 synthetic review card", "", f"Candidate: {r['id']}",
           f"Protocol SHA-256: {report['protocol_sha256']}",
           f"Candidate SHA-256: {r['subject_sha256']}",
           f"Disposition: {r['disposition']} (not authorization)",
           f"Service: {r['service_status']}", "",
           "## Period accounting (fictional units)", "",
           "| Period | Facility energy | Grid headroom | Local consumption | Remote generation water | Operational carbon |",
           "|---|---:|---:|---:|---:|---:|"]
    for k,p in r["periods"].items():
        lines.append(f"| {k} | missing | missing | missing | missing | missing |" if p is None else
            f"| {k} | {p['facility_energy']} | {p['shared_grid_headroom']} | {p['local_consumption']} | {p['remote_generation_water']} | {p['operational_carbon']} |")
    lines+=["","## Machine checks"]
    for period,p in r["periods"].items():
        if p is None:
            lines.append(f"- {period}: unknown (missing)")
        else:
            lines.extend(f"- {period}/{k}: {'pass' if v else 'FAIL'}" for k,v in p["checks"].items())
    lines.extend(f"- site/{k}: {'pass' if v else 'FAIL'}" for k,v in r["site_checks"].items())
    lines+=["","## Human review attestations (synthetic; not authenticated)"]
    for k,v in r["reviews"].items():
        pin="missing" if v["record"] is None else v["record"]["sha256"]
        reasons=", ".join(v["reasons"]) or "none recorded"
        lines.append(f"- {k}: {v['state']}; digest {pin}; issues: {reasons}")
    lines+=["",f"Omitted axes: {', '.join(r['omitted_axes']) or 'none declared'}",
            "Economic benefit (not used in disposition): "+str(r["economic_benefit"]),
            "No real-world authorization. Inspect the full JSON for inputs, caps, provenance and limitations.",""]
    return "\n".join(lines)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol",type=Path)
    parser.add_argument("--protocol-sha256",required=True)
    parser.add_argument("--review-card",help="render one candidate as a human-readable review card")
    args=parser.parse_args()
    try:
        result=evaluate(args.protocol.read_bytes(),args.protocol_sha256)
        output=review_card(result,args.review_card) if args.review_card else common.canonical(result).decode()
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(output,end="")


if __name__=="__main__":
    main()

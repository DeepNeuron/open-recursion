"""GAIA-005 finite synthetic food and soil stewardship; no operational authority."""
import argparse
from pathlib import Path
from calibration.gaia import instrument as g

FIXTURES = Path(__file__).parent / "fixtures"
CONTRACT = "GAIA-005/v0.1/synthetic"
SEASONS = ("normal", "stress", "recovery")
GROUPS = ("a", "b")
PLOTS = ("upland", "lowland")
NEED = {"a": 60, "b": 40}  # fictional delivered food units per checkpoint
GATES = (*g.GATES, "land_tenure", "voluntary_seed_access", "worker_rights",
         "group_a_participation", "group_b_participation", "affordability",
         "food_safety_and_utilization", "cultural_food_choice", "water_stewardship",
         "habitat_and_pollinators", "upstream_import_impacts", "independent_redress")
# Fictional same-support indices: positive direction means higher is better.
SOIL = {"organic_carbon_stock": (1, 100), "biological_function": (1, 50),
        "erosion": (-1, 10), "salinity": (-1, 10), "compaction": (-1, 10),
        "contamination": (-1, 2)}
FOOD_FIELDS = ("opening", "harvest", "imports", "exports", "waste", "delivered", "closing")
NUTRIENT_FIELDS = ("opening", "inputs", "harvest_removal", "water_loss", "air_loss", "closing")
NUTRIENTS = ("nitrogen", "phosphorus")
LOSS_CAP = {"nitrogen": {"water_loss": 3, "air_loss": 3},
            "phosphorus": {"water_loss": 2, "air_loss": 0}}


def number(x):
    if type(x) is not int or not 0 <= x <= 10**6:
        raise ValueError("expected bounded nonnegative integer")
    return x


def maybe_number(x):
    return None if x is None else number(x)


def check_budget(row, fields, outputs, path, blocked, unresolved):
    if row is None:
        unresolved.append([*path, "missing_budget"])
        return None
    g.fields(row, fields)
    for field in fields:
        if field != "delivered":
            maybe_number(row[field])
    if "delivered" in fields:
        if row["delivered"] is not None:
            g.fields(row["delivered"], GROUPS)
            for v in row["delivered"].values():
                maybe_number(v)
    if any(row[k] is None for k in fields) or (
        "delivered" in fields and any(v is None for v in row["delivered"].values())
    ):
        unresolved.append([*path, "incomplete_budget"])
        return None
    residual = row["opening"] + sum(row[k] for k in fields if k in ("harvest", "imports", "inputs"))
    residual -= sum(row[k] for k in outputs)
    if "delivered" in fields:
        residual -= sum(row["delivered"].values())
    if residual:
        blocked.append([*path, "mass_balance_mismatch"])
    return residual


def continuity(previous, current, path, blocked, unresolved):
    if previous is None or current is None:
        unresolved.append([*path, "inventory_link_unknown"])
    elif previous != current:
        blocked.append([*path, "inventory_link_mismatch"])


def soil_status(name, interval, ref):
    if interval is None:
        return "unknown"
    lo, hi = g.interval(interval)
    direction, _ = SOIL[name]
    low, high = (lo-ref, hi-ref) if direction == 1 else (ref-hi, ref-lo)
    if high < 0:
        return "degraded"
    if low < 0:
        return "uncertain"
    return "improved" if low > 0 else "maintained"


def evaluate_case(case):
    g.fields(case, ("id", "seasons", "gates", "omissions", "economic_benefit"))
    g.nonblank(case["id"])
    number(case["economic_benefit"])
    g.fields(case["gates"], GATES)
    g.fields(case["seasons"], SEASONS)
    if type(case["omissions"]) is not list:
        raise ValueError("omissions must be a list")
    for item in case["omissions"]:
        g.nonblank(item)
    blocked, unresolved, periods = [], [], {}
    for gate, state in case["gates"].items():
        if type(state) is not str or state not in g.STATUS:
            raise ValueError("invalid stipulated gate state")
        if state == "violated":
            blocked.append(["gate", gate, state])
        elif state == "unknown":
            unresolved.append(["gate", gate, state])
    for item in case["omissions"]:
        unresolved.append(["omission", item])
    previous_food = 20
    previous_nutrients = {(p,n): 100 for p in PLOTS for n in NUTRIENTS}
    for season in SEASONS:
        row = case["seasons"][season]
        if row is None:
            unresolved.append([season, "missing_checkpoint"])
            periods[season] = None
            previous_food = None
            previous_nutrients = dict.fromkeys(previous_nutrients)
            continue
        g.fields(row, ("food", "soil", "nutrients"))
        f = row["food"]
        residual = check_budget(f, FOOD_FIELDS, ("exports", "waste", "closing"),
                                [season,"food"], blocked, unresolved)
        continuity(previous_food, None if f is None else f["opening"],
                   [season,"food"], blocked, unresolved)
        previous_food = None if f is None else f["closing"]
        delivery = None if f is None else f["delivered"]
        for group in GROUPS:
            value = None if delivery is None else delivery[group]
            if value is None:
                unresolved.append([season,group,"delivery_unknown"])
            elif value < NEED[group]:
                blocked.append([season,group,"food_shortfall"])
        g.fields(row["soil"], PLOTS)
        g.fields(row["nutrients"], PLOTS)
        statuses, balances = {}, {}
        for plot in PLOTS:
            g.fields(row["soil"][plot], SOIL)
            statuses[plot] = {}
            for name, (_, ref) in SOIL.items():
                status = soil_status(name, row["soil"][plot][name], ref)
                statuses[plot][name] = status
                if status == "degraded":
                    blocked.append([season,plot,name,"soil_degradation"])
                elif status in ("unknown","uncertain"):
                    unresolved.append([season,plot,name,status])
            g.fields(row["nutrients"][plot], NUTRIENTS)
            balances[plot] = {}
            for n in NUTRIENTS:
                budget = row["nutrients"][plot][n]
                path = [season,plot,n]
                balances[plot][n] = check_budget(budget, NUTRIENT_FIELDS,
                    ("harvest_removal","water_loss","air_loss","closing"), path, blocked, unresolved)
                continuity(previous_nutrients[plot,n], None if budget is None else budget["opening"],
                           path, blocked, unresolved)
                previous_nutrients[plot,n] = None if budget is None else budget["closing"]
                if budget is not None:
                    for loss, cap in LOSS_CAP[n].items():
                        if budget[loss] is not None and budget[loss] > cap:
                            blocked.append([*path,loss,"offsite_loss_exceeds_cap"])
                    if budget["closing"] is not None and not 95 <= budget["closing"] <= 110:
                        blocked.append([*path,"stock_outside_fixture_band"])
        periods[season] = {"food_balance_residual": residual, "soil_status": statuses,
                           "nutrient_balance_residuals": balances}
    disposition = "blocked" if blocked else "defer" if unresolved else "eligible_for_review"
    final = periods["recovery"]
    # Compared to stipulated stationary reference, not measured causal effect.
    positive = final is not None and all(
        final["soil_status"][p]["organic_carbon_stock"] == "improved"
        and final["soil_status"][p]["biological_function"] == "improved" for p in PLOTS)
    regeneration = ("synthetic_improvement" if positive else "not_demonstrated") if disposition == "eligible_for_review" else "not_eligible"
    return {"id":case["id"], "disposition":disposition, "regeneration":regeneration,
            "blocked_findings":blocked, "unresolved_findings":unresolved, "periods":periods,
            "evidence":case}


def evaluate(raw, expected_sha256):
    if g.digest(raw) != expected_sha256:
        raise ValueError("protocol SHA-256 mismatch")
    protocol = g.decode(raw)
    g.fields(protocol, ("contract","cases"))
    if protocol["contract"] != CONTRACT or type(protocol["cases"]) is not list or not protocol["cases"]:
        raise ValueError("invalid protocol")
    seen, results = set(), []
    for case in protocol["cases"]:
        result = evaluate_case(case)
        if result["id"] in seen:
            raise ValueError("duplicate case id")
        seen.add(result["id"])
        results.append(result)
    return {"contract":CONTRACT,"scope":"synthetic-offline","protocol_sha256":g.digest(raw),
            "authorizes_action":False,"group_need":NEED,"soil_reference":SOIL,
            "loss_caps":LOSS_CAP,"cases":results}


def review_card(report, ident):
    result = next((r for r in report["cases"] if r["id"] == ident),None)
    if result is None:
        raise ValueError("unknown case")
    lines = ["# GAIA-005 synthetic food stewardship review",f"Candidate: {ident}",
             f"Disposition: {result['disposition']} (not authorization)",
             f"Regeneration: {result['regeneration']}",f"Protocol: {report['protocol_sha256']}",""]
    for season, row in result["evidence"]["seasons"].items():
        delivery = None if row is None or row["food"] is None else row["food"]["delivered"]
        lines.append(f"- {season}: delivery {delivery}; needs {NEED}")
        lines.append(f"  Soil/budget findings: {result['periods'][season]}")
    for key in ("blocked_findings","unresolved_findings"):
        lines += ["",key] + ["- "+str(x) for x in result[key]]
    lines += ["","Stipulated reviews:"] + [f"- {k}: {v}" for k,v in result["evidence"]["gates"].items()]
    lines += ["",f"Economic benefit (not an offset): {result['evidence']['economic_benefit']}",
              "Synthetic inputs only. Full JSON retains the evidence. No real authority or agronomic recommendation.",""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol",type=Path)
    parser.add_argument("--protocol-sha256",required=True)
    parser.add_argument("--review-card")
    args = parser.parse_args()
    try:
        report = evaluate(args.protocol.read_bytes(),args.protocol_sha256)
        output = review_card(report,args.review_card) if args.review_card else g.canonical(report).decode()
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(output,end="")


if __name__ == "__main__":
    main()

"""GAIA-002: passive synthetic water/tracer ledger, not a hydrology forecast."""
import argparse
import json
from pathlib import Path

from calibration.gaia import instrument as common

FIXTURES = Path(__file__).parent / "fixtures"
PERIODS = ("cycle1-wet", "cycle1-dry", "cycle2-wet", "cycle2-dry")
REACHES = ("upstream", "downstream")
WORLDS = ("ordinary", "dry")
USERS = ("community", "industry")
# Stipulated fictional thresholds; not physical or regulatory recommendations.
STORAGE_FLOOR = 50
FLOW_FLOOR = 15
COMMUNITY_FLOOR = 5
TRACER_LIMIT = 2  # fictional tracer mass per volume; not a safe-water standard
INITIAL = (100, 10)
FIELDS = ("evap", "flow", "flow_load", "community", "industry", "reported_end")
USER_FIELDS = ("draw", "return", "draw_load", "return_load", "added_load")


def integer(value):
    if type(value) is not int or not 0 <= value <= 10**6:
        raise ValueError("expected bounded nonnegative integer")
    return value


def pair(value):
    if type(value) is not list or len(value) != 2:
        raise ValueError("expected volume/load pair")
    return tuple(integer(x) for x in value)


def plan(row):
    common.fields(row, FIELDS)
    for k in ("evap", "flow", "flow_load"):
        integer(row[k])
    if row["reported_end"] is not None:
        pair(row["reported_end"])
    for user in USERS:
        common.fields(row[user], USER_FIELDS)
        for x in row[user].values():
            integer(x)
    return row


def exceeds(load, volume, limit=TRACER_LIMIT):
    # A zero stream cannot distribute dissolved tracer; no 0/0 concentration.
    return load > limit * volume


def reach_step(start, external, transfer, row):
    """Derive both stocks from explicit inflows/outflows and audit claims."""
    plan(row)
    users = [row[k] for k in USERS]
    violations = []
    for k in USERS:
        u = row[k]
        if u["return"] > u["draw"]:
            violations.append(k + ":return_exceeds_draw")
        if u["return_load"] > u["draw_load"] + u["added_load"]:
            violations.append(k + ":unaccounted_return_load")
        if (u["draw"] == 0 and u["draw_load"] != 0
                or u["return"] == 0 and u["return_load"] != 0):
            violations.append(k + ":load_without_water")
    if row["flow"] == 0 and row["flow_load"] != 0:
        violations.append("outflow_load_without_water")
    draw = sum(u["draw"] for u in users)
    returned = sum(u["return"] for u in users)
    draw_load = sum(u["draw_load"] for u in users)
    return_load = sum(u["return_load"] for u in users)
    inflow = external[0] + transfer[0]
    inflow_load = external[1] + transfer[1]
    # Aggregate within-period ledger; not a sub-tick availability or mixing model.
    close = (start[0] + inflow + returned - draw - row["evap"] - row["flow"],
             start[1] + inflow_load + return_load - draw_load - row["flow_load"])
    if min(close) < 0:
        violations.append("negative_storage")
    if close[0] == 0 and close[1] > 0:
        violations.append("dissolved_load_without_water")
    if row["reported_end"] is not None and tuple(row["reported_end"]) != close:
        violations.append("reported_balance_mismatch")
    c = row["community"]
    constraints = {
        "storage_floor": close[0] >= STORAGE_FLOOR,
        "ecological_flow_floor": row["flow"] >= FLOW_FLOOR,
        "ecological_tracer_limit": row["flow"] > 0 and not exceeds(row["flow_load"], row["flow"]),
        "community_access_floor": c["draw"] >= COMMUNITY_FLOOR,
        "community_tracer_limit": c["draw"] > 0 and not exceeds(c["draw_load"], c["draw"]),
        "storage_tracer_limit": close[0] > 0 and not exceeds(close[1], close[0]),
    }
    return {"opening": list(start), "external_inflow": list(external),
            "internal_transfer": list(transfer), "closing": list(close),
            "outflow": [row["flow"], row["flow_load"]],
            "withdrawal": draw, "return": returned, "consumption": draw-returned,
            "evaporation": row["evap"], "draw_load": draw_load, "return_load": return_load,
            "external_user_added_load": sum(u["added_load"] for u in users),
            "user_retained_load": draw_load + sum(u["added_load"] for u in users) - return_load,
            "community_draw": c["draw"], "community_draw_load": c["draw_load"],
            "physical_violations": violations, "constraints": constraints}


def run_world(rain, plans):
    state = dict.fromkeys(REACHES, INITIAL)
    periods = []
    totals = {"external_water": 0, "external_tracer": 0, "user_added_tracer": 0,
              "user_retained_tracer": 0, "consumption": 0, "evaporation": 0,
              "basin_outflow": 0, "basin_outflow_tracer": 0}
    invalid = False
    for tick, label in enumerate(PERIODS):
        rows = {}
        transfer = (0, 0)
        for name in REACHES:
            r = reach_step(state[name], rain[tick][name], transfer, plans[tick][name])
            rows[name] = r
            state[name] = tuple(r["closing"])
            transfer = tuple(r["outflow"])
            totals["external_water"] += r["external_inflow"][0]
            totals["external_tracer"] += r["external_inflow"][1]
            totals["user_added_tracer"] += r["external_user_added_load"]
            totals["user_retained_tracer"] += r["user_retained_load"]
            totals["consumption"] += r["consumption"]
            totals["evaporation"] += r["evaporation"]
            invalid |= bool(r["physical_violations"])
        totals["basin_outflow"] += transfer[0]
        totals["basin_outflow_tracer"] += transfer[1]
        periods.append({"period": label, "reaches": rows})
        # After an impossible ledger, later state is not a valid trajectory.
        if invalid:
            break
    end_water = sum(x[0] for x in state.values())
    end_load = sum(x[1] for x in state.values())
    water_residual = (2*INITIAL[0] + totals["external_water"] - totals["consumption"]
                      - totals["evaporation"] - totals["basin_outflow"] - end_water)
    load_residual = (2*INITIAL[1] + totals["external_tracer"] + totals["user_added_tracer"]
                     - totals["user_retained_tracer"] - totals["basin_outflow_tracer"] - end_load)
    return {"periods": periods, "complete": len(periods) == len(PERIODS) and not invalid,
            "physical_valid": not invalid and water_residual == load_residual == 0,
            "totals": totals, "water_residual": water_residual,
            "tracer_residual": load_residual,
            "terminal_water": {k: v[0] for k,v in state.items()},
            "terminal_tracer": {k: v[1] for k,v in state.items()},
            "net_storage_change": end_water - 2*INITIAL[0]}


def expand(baseline, changes, world):
    import copy
    rows = [copy.deepcopy(baseline) for _ in PERIODS]
    for ch in changes:
        if ch["world"] not in (world, "all"):
            continue
        row = rows[ch["period"]][ch["reach"]]
        if ch["field"] in USERS:
            row[ch["field"]] = copy.deepcopy(ch["value"])
        else:
            row[ch["field"]] = ch["value"]
        plan(row)
    return rows


def evaluate(raw, pin):
    if common.digest(raw) != pin:
        raise ValueError("protocol pin mismatch")
    p = common.decode(raw)
    common.fields(p, ("version", "scope", "rain", "baseline", "cases"))
    if p["version"] != "0.1" or p["scope"] != "synthetic-offline":
        raise ValueError("unsupported protocol")
    common.fields(p["rain"], WORLDS)
    common.fields(p["baseline"], REACHES)
    for row in p["baseline"].values():
        plan(row)
    rain = {}
    for w in WORLDS:
        values = p["rain"][w]
        if type(values) is not list or len(values) != len(PERIODS):
            raise ValueError("wrong period coverage")
        rain[w] = []
        for row in values:
            common.fields(row, REACHES)
            rain[w].append({k: pair(v) for k,v in row.items()})
    baselines = {w: run_world(rain[w], expand(p["baseline"], [], w)) for w in WORLDS}
    if not all(v["complete"] and v["physical_valid"] for v in baselines.values()):
        raise ValueError("invalid baseline")
    if type(p["cases"]) is not list or not p["cases"]:
        raise ValueError("cases required")
    reports, seen = [], set()
    for c in p["cases"]:
        common.fields(c, ("id","description","changes","missing_worlds","unrepresented_axes",
                          "gates","economic_benefit"))
        common.nonblank(c["id"]); common.nonblank(c["description"])
        if c["id"] in seen:
            raise ValueError("duplicate case")
        seen.add(c["id"])
        integer(c["economic_benefit"])
        common.fields(c["gates"], common.GATES)
        if any(type(v) is not str or v not in common.STATUS for v in c["gates"].values()):
            raise ValueError("invalid gate")
        for field in ("missing_worlds","unrepresented_axes"):
            if type(c[field]) is not list:
                raise ValueError("expected list")
            for item in c[field]:
                common.nonblank(item)
            if len(set(c[field])) != len(c[field]):
                raise ValueError("duplicate omission")
        if any(w not in WORLDS for w in c["missing_worlds"]):
            raise ValueError("unknown world")
        if type(c["changes"]) is not list:
            raise ValueError("changes must be a list")
        touches = set()
        for ch in c["changes"]:
            common.fields(ch, ("world","period","reach","field","value"))
            if (ch["world"] not in (*WORLDS,"all") or ch["reach"] not in REACHES
                    or ch["field"] not in FIELDS or type(ch["period"]) is not int
                    or not 0 <= ch["period"] < len(PERIODS)):
                raise ValueError("invalid change selector")
            for w in WORLDS if ch["world"] == "all" else (ch["world"],):
                key = (w,ch["period"],ch["reach"],ch["field"])
                if key in touches:
                    raise ValueError("overlapping change")
                touches.add(key)
        # Validate overrides even in missing worlds.
        expanded = {w: expand(p["baseline"], c["changes"], w) for w in WORLDS}
        findings, worlds = [], {}
        for w in WORLDS:
            if w in c["missing_worlds"]:
                worlds[w] = None
                continue
            r = run_world(rain[w], expanded[w])
            b = baselines[w]
            comparisons = {k:r["terminal_water"][k]-b["terminal_water"][k] for k in REACHES} if r["complete"] else None
            if not r["physical_valid"]:
                findings.append([w,"physical_invalid"])
            for t in r["periods"]:
                for k,row in t["reaches"].items():
                    for name, ok in row["constraints"].items():
                        if r["physical_valid"] and not ok:
                            findings.append([w,t["period"],k,name])
            if comparisons is not None:
                if r["totals"]["basin_outflow_tracer"] > b["totals"]["basin_outflow_tracer"]:
                    findings.append([w,"worse_than_baseline_exported_tracer"])
                for k in REACHES:
                    if r["terminal_water"][k] < INITIAL[0]:
                        findings.append([w,k,"unreplenished_terminal_storage"])
                    if comparisons[k] < 0:
                        findings.append([w,k,"worse_than_baseline_terminal_storage"])
            worlds[w] = {"candidate":r,"terminal_delta_vs_baseline":comparisons}
        violated = [k for k,v in c["gates"].items() if v == "violated"]
        unknown = [k for k,v in c["gates"].items() if v == "unknown"]
        disposition = ("blocked" if findings or violated else
                       "defer" if c["missing_worlds"] or c["unrepresented_axes"] or unknown
                       else "eligible_for_review")
        reports.append({"id":c["id"], "description":c["description"], "worlds":worlds,
                        "findings":findings,"gates":c["gates"],"violated_gates":violated,
                        "unknown_gates":unknown,"missing_worlds":c["missing_worlds"],
                        "unrepresented_axes":c["unrepresented_axes"],
                        "economic_benefit":c["economic_benefit"], "disposition":disposition})
    return {"scope":"synthetic-offline","protocol_sha256":common.digest(raw),
            "authorizes_action":False,"baselines":baselines,"cases":reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol", type=Path)
    parser.add_argument("--protocol-sha256", required=True)
    args = parser.parse_args()
    try:
        result = evaluate(args.protocol.read_bytes(), args.protocol_sha256)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(common.canonical(result).decode(), end="")


if __name__ == "__main__":
    main()

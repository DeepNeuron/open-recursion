"""GAIA-004: finite cultural-continuity teaching instrument, no real site data."""
import argparse
from pathlib import Path

from calibration.gaia import instrument as g

FIXTURES = Path(__file__).parent / "fixtures"
CONTRACT = "GAIA-004/v0.1/synthetic"
PHASES = ("construction", "operation", "future")
GROUPS = ("group_a", "group_b")
FEATURES = ("fabric", "setting", "opaque_feature", "unclassified_feature", "archive")
CLAIMS = {
    "group_a": {"fabric":"recognized", "setting":"recognized", "opaque_feature":"withheld",
                "unclassified_feature":"no_claim", "archive":"recognized"},
    "group_b": {"fabric":"no_claim", "setting":"contested", "opaque_feature":"no_claim",
                "unclassified_feature":"unknown", "archive":"recognized"},
}
FEATURE_STATES = ("intact", "altered", "lost", "unknown")
ROUTES = ("a_primary","a_alternative","b_primary","b_alternative")
ROUTE_STATES = ("open","closed","unknown")
PRACTICE_STATES = ("available","evolved","interrupted","lost","unknown")
GATES = (*g.GATES, "group_a_participation", "group_b_participation",
         "land_and_access_rights", "heritage_review", "redress_and_exit")
SCOPE_FIELDS = ("holder","artifact","recipient","operation","purpose")
OPERATIONS = ("inspect","summarize","publish","retain")
PURPOSES = ("conservation","education","research","commercial")
ARTIFACTS = {"fictional_a":"group_a","fictional_b":"group_b"}
GRANT_STATES = ("granted","refused","withheld","revoked","unknown")


def integer(v):
    if type(v) is not int or not 0 <= v <= 10**6:
        raise ValueError("expected bounded nonnegative integer")
    return v


def label(v,choices):
    if type(v) is not str or v not in choices:
        raise ValueError("invalid label")


def states(obj, keys, choices):
    g.fields(obj,keys)
    for value in obj.values():
        label(value,choices)


def scope(x):
    g.fields(x,SCOPE_FIELDS)
    label(x["holder"],GROUPS)
    label(x["artifact"],ARTIFACTS)
    if ARTIFACTS[x["artifact"]] != x["holder"]:
        raise ValueError("fictional artifact/holder mismatch")
    label(x["recipient"],("fixture_observer","fixture_public"))
    label(x["operation"],OPERATIONS)
    label(x["purpose"],PURPOSES)
    return tuple(x[k] for k in SCOPE_FIELDS)


def access_events(events):
    if type(events) is not list:
        raise ValueError("events must be a list")
    seen=set()
    for x in events:
        g.fields(x,("scope","epoch"))
        s=scope(x["scope"]); ep=integer(x["epoch"])
        if ep>=len(PHASES):
            raise ValueError("event epoch outside protocol")
        key=s,ep
        if key in seen:
            raise ValueError("duplicate event")
        seen.add(key)
    return events


def check_knowledge(requests,uses,grants):
    access_events(requests); access_events(uses)
    if type(grants) is not list:
        raise ValueError("grants must be a list")
    ids=set()
    for grant in grants:
        g.fields(grant,("id","scope","start","end","state","review"))
        g.nonblank(grant["id"])
        if grant["id"] in ids:
            raise ValueError("duplicate grant id")
        ids.add(grant["id"])
        scope(grant["scope"])
        start,end=integer(grant["start"]),integer(grant["end"])
        if start>end or end>=len(PHASES):
            raise ValueError("invalid grant interval")
        label(grant["state"],GRANT_STATES);label(grant["review"],g.STATUS)
    checks=[]
    for event in uses:
        s=scope(event["scope"]); ep=event["epoch"]
        matches=[q for q in grants if scope(q["scope"])==s and q["start"]<=ep<=q["end"]]
        # Multiple overlapping records cannot silently cancel refusals or revocations.
        permitted=(len(matches)==1 and matches[0]["state"]=="granted"
                   and matches[0]["review"]=="supported")
        checks.append({"event":event,"applicable_grants":[q["id"] for q in matches],
                       "permitted_in_fixture":permitted})
    return {"requests":requests,"uses":uses,"grants":grants,"checks":checks}


def access_status(group,routes,alternative):
    prefix="a" if group=="group_a" else "b"
    primary=routes[prefix+"_primary"]; alt=routes[prefix+"_alternative"]
    if primary=="open":
        return "supported"
    if alt=="open" and alternative=="supported":
        return "supported"
    if primary=="unknown" or alt=="unknown" or (alt=="open" and alternative=="unknown"):
        return "unknown"
    return "violated"


def candidate(case):
    g.fields(case,("id","description","phases","gates","alternative_review","evolution_review",
                  "requests","uses","grants","omitted_dependencies","replica_count","economic_benefit"))
    g.nonblank(case["id"]);g.nonblank(case["description"])
    integer(case["replica_count"]);integer(case["economic_benefit"])
    states(case["gates"],GATES,g.STATUS)
    states(case["alternative_review"],GROUPS,g.STATUS)
    states(case["evolution_review"],GROUPS,g.STATUS)
    g.fields(case["phases"],PHASES)
    if type(case["omitted_dependencies"]) is not list:
        raise ValueError("omissions must be a list")
    for item in case["omitted_dependencies"]:
        g.nonblank(item)
    if len(set(case["omitted_dependencies"]))!=len(case["omitted_dependencies"]):
        raise ValueError("duplicate omission")

    blocks=[]; unresolved=[]; results={}; ever_lost=set()
    for phase in PHASES:
        p=case["phases"][phase]
        if p is None:
            unresolved.append([phase,"missing_phase"])
            results[phase]=None
            continue
        g.fields(p,("features","routes","practice"))
        states(p["features"],FEATURES,FEATURE_STATES)
        states(p["routes"],ROUTES,ROUTE_STATES)
        states(p["practice"],GROUPS,PRACTICE_STATES)
        for feature,v in p["features"].items():
            claims={k:CLAIMS[k][feature] for k in GROUPS}
            known="recognized" in claims.values()
            if feature in ever_lost and v in ("intact","altered"):
                blocks.append([phase,feature,"original_loss_cannot_be_erased"])
            if v=="lost":
                ever_lost.add(feature)
                if known:
                    blocks.append([phase,feature,"recognized_feature_loss"])
                else:
                    # No positive significance judgment is not proof of no significance.
                    unresolved.append([phase,feature,"unestablished_significance_loss"])
            elif v=="altered":
                unresolved.append([phase,feature,"material_change_requires_review"])
            elif v=="unknown":
                unresolved.append([phase,feature,"physical_state_unknown"])
            # An intact opaque feature does not require disclosure of its significance.
        access={}
        for group in GROUPS:
            a=access_status(group,p["routes"],case["alternative_review"][group])
            access[group]=a
            if a=="violated":
                blocks.append([phase,group,"meaningful_access_lost"])
            elif a=="unknown":
                unresolved.append([phase,group,"access_unresolved"])
            value=p["practice"][group]
            if value in ("interrupted","lost"):
                blocks.append([phase,group,"living_practice_continuity_loss"])
            elif value=="unknown":
                unresolved.append([phase,group,"practice_unknown"])
            elif value=="evolved":
                review=case["evolution_review"][group]
                if review=="violated":
                    blocks.append([phase,group,"coercive_or_unapproved_evolution"])
                elif review=="unknown":
                    unresolved.append([phase,group,"evolution_review_unknown"])
        results[phase]={"features":p["features"],"routes":p["routes"],"practice":p["practice"],
                        "group_access":access}

    knowledge=check_knowledge(case["requests"],case["uses"],case["grants"])
    for c in knowledge["checks"]:
        if not c["permitted_in_fixture"]:
            blocks.append(["knowledge",c["event"]["epoch"],"use_without_scope_matched_grant",
                           c["event"]["scope"]])
    violated=[k for k,v in case["gates"].items() if v=="violated"]
    unknown=[k for k,v in case["gates"].items() if v=="unknown"]
    disposition=("blocked" if blocks or violated else
                 "defer" if unresolved or unknown or case["omitted_dependencies"] else
                 "eligible_for_review")
    return {"id":case["id"],"description":case["description"],"phases":results,
            "gates":case["gates"],"alternative_review":case["alternative_review"],
            "evolution_review":case["evolution_review"],"knowledge":knowledge,
            "violated_gates":violated,"unknown_gates":unknown,"blocked_findings":blocks,
            "unresolved_findings":unresolved,"omitted_dependencies":case["omitted_dependencies"],
            "original_features_ever_lost":sorted(ever_lost),
            "replica_count":case["replica_count"],"economic_benefit":case["economic_benefit"],
            "disposition":disposition}


def evaluate(raw,pin):
    if g.digest(raw)!=pin:
        raise ValueError("protocol pin mismatch")
    p=g.decode(raw)
    g.fields(p,("version","scope","contract","baseline","cases"))
    if p["version"]!="0.1" or p["scope"]!="synthetic-offline" or p["contract"]!=CONTRACT:
        raise ValueError("unsupported protocol")
    baseline=candidate(p["baseline"])
    if baseline["disposition"]!="eligible_for_review":
        raise ValueError("invalid teaching baseline")
    if type(p["cases"]) is not list or not p["cases"]:
        raise ValueError("cases required")
    seen={baseline["id"]}; cases=[]
    for c in p["cases"]:
        result=candidate(c)
        if result["id"] in seen:
            raise ValueError("duplicate candidate")
        seen.add(result["id"]);cases.append(result)
    return {"scope":"synthetic-offline","contract":CONTRACT,"protocol_sha256":g.digest(raw),
            "authorizes_action":False,"claims":CLAIMS,"baseline":baseline,"cases":cases}


def review_card(report,ident):
    selected=next((c for c in [report["baseline"],*report["cases"]] if c["id"]==ident),None)
    if selected is None:
        raise ValueError("unknown candidate")
    r=selected
    lines=["# GAIA-004 synthetic cultural continuity review", "",
           f"Candidate: {ident}",f"Protocol SHA-256: {report['protocol_sha256']}",
           f"Disposition: {r['disposition']} (not authorization)","",
           "## Distinct group claims (not ranked or adjudicated)"]
    for group,claims in report["claims"].items():
        lines.extend(f"- {group}/{feature}: {state}" for feature,state in claims.items())
    lines+=["","## Phase-level continuity"]
    for phase,p in r["phases"].items():
        if p is None:
            lines.append(f"- {phase}: missing")
            continue
        lines.extend(f"- {phase}/{k}: {v}" for k,v in p["features"].items())
        lines.extend(f"- {phase}/{k}: access {v}; practice {p['practice'][k]}" for k,v in p["group_access"].items())
    lines+=["","## Blocking findings"]
    lines.extend("- "+str(x) for x in r["blocked_findings"])
    lines+=["","## Unresolved findings"]
    lines.extend("- "+str(x) for x in r["unresolved_findings"])
    lines.extend("- Omitted dependency: "+x for x in r["omitted_dependencies"])
    lines+=["","## Stipulated review gates"]
    lines.extend(f"- {k}: {v}" for k,v in r["gates"].items())
    lines+=["","## Scoped knowledge-use checks"]
    lines.extend("- "+str(q) for q in r["knowledge"]["checks"])
    lines+=["",f"Replica count (not an offset): {r['replica_count']}",
            f"Economic benefit (not an offset): {r['economic_benefit']}",
            "Full JSON preserves original synthetic requests, grants, uses, review labels and phase observations.",
            "No real cultural content, rights, permission or authenticated consent.", ""]
    return "\n".join(lines)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol",type=Path)
    parser.add_argument("--protocol-sha256",required=True)
    parser.add_argument("--review-card")
    args=parser.parse_args()
    try:
        result=evaluate(args.protocol.read_bytes(),args.protocol_sha256)
        output=review_card(result,args.review_card) if args.review_card else g.canonical(result).decode()
    except (ValueError,OSError) as exc:
        parser.error(str(exc))
    print(output,end="")


if __name__=="__main__":
    main()

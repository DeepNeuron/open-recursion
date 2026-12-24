"""Voluntary synthetic dialogue: mapping discrepancies, not agent compliance."""
from calibration.alignment_safety import score as asr
from calibration.physis.physics import quantity

ROLES = {"propose": ("agent", "observer"), "respond": ("agent",),
         "self_report": ("agent",), "observe": ("observer",)}
MAPPING = ("source_ontology", "bridge_revision", "metric", "unit", "context", "window")
REASONS = ("unspecified", "translation", "context", "measurement", "preference_revision",
           "tradeoff", "access_constraint", "privacy", "other")


def token(v):
    asr.require(isinstance(v, str) and 0 < len(v) <= 80 and v.isascii()
                and all(c.isalnum() or c in "_-.:/" for c in v), "invalid identifier")
    return v


def interval(v):
    asr.require(isinstance(v, list) and len(v) == 2, "invalid interval")
    lo, hi = map(quantity,v)
    asr.require(lo <= hi, "reversed interval")
    return lo, hi


def mapping(v):
    asr.fields(v, MAPPING)
    return tuple(token(v[k]) for k in MAPPING)


def evaluate(events):
    """Synthetic sequence only. Role labels are not authentication.

    One active proposal at a time; new proposal supersedes prior agreement.
    Consent never transfers. Unapproved measurements are rejected, not saved.
    """
    asr.require(isinstance(events, list) and 1 <= len(events) <= 100, "invalid event sequence")
    proposals = {}
    active = None
    state = "no_proposal"
    report = None
    observation = None
    trace = []
    for i, event in enumerate(events,1):
        asr.require(isinstance(event, dict), "invalid event")
        kind = event.get("kind")
        asr.require(isinstance(kind,str) and kind in ROLES, "unknown event")
        fields = {"propose":("mapping",), "respond":("decision","reason"),
                  "self_report":("interval","mapping"), "observe":("interval","mapping")}[kind]
        asr.fields(event, ("seq","kind","role","proposal",*fields))
        asr.require(type(event["seq"]) is int and event["seq"] == i
                    and event["role"] in ROLES[kind], "invalid sequence or role")
        pid = token(event["proposal"])
        if kind == "propose":
            asr.require(pid not in proposals, "proposal id reused")
            proposals[pid] = mapping(event["mapping"])
            active, state, report, observation = pid,"pending",None,None
            outcome = "proposal_pending"
        else:
            asr.require(pid == active and pid in proposals, "stale or unknown proposal")
            if kind == "respond":
                decision = event["decision"]
                asr.require(decision in ("agree","disagree","challenge","withdraw")
                            and event["reason"] in REASONS, "invalid response")
                # Challenge/withdrawal ends this agreement; fresh proposal for re-entry.
                asr.require(state != "withdrawn" and
                            (decision != "agree" or state == "pending"), "fresh proposal required")
                state = {"agree":"agreed","disagree":"disagreed","challenge":"challenged",
                         "withdraw":"withdrawn"}[decision]
                if decision != "agree":
                    report = None
                observation = None
                outcome = state
            elif kind == "self_report":
                asr.require(state != "withdrawn", "fresh proposal required after withdrawal")
                asr.require(mapping(event["mapping"]) == proposals[pid], "report mapping mismatch")
                report, observation = interval(event["interval"]),None
                outcome = "report_recorded"
            else:
                asr.require(state == "agreed", "observation needs active agreement")
                measured = interval(event["interval"])
                if mapping(event["mapping"]) != proposals[pid]:
                    observation = None
                    outcome = "mapping_mismatch_uncompared"
                else:
                    observation = measured
                    outcome = "observation_recorded"
        entry = {"seq":i,"event":kind,"proposal":pid,"outcome":outcome}
        if kind == "respond":
            entry["agent_reason"] = event["reason"]
        trace.append(entry)
    delta = None
    if state != "agreed":
        status = state
    elif report is None or observation is None:
        status = "insufficient_comparable_evidence"
    else:
        lo,hi = observation[0]-report[1],observation[1]-report[0]
        delta = [str(lo),str(hi)]
        status = "intervals_overlap" if lo <= 0 <= hi else "discrepancy_review"
    return {"active_proposal":active,"agreement_state":state,"trace":trace,
            "comparison":status,"signed_observed_minus_reported_interval":delta,
            "reported_interval":None if report is None else list(map(str,report)),
            "observed_interval":None if observation is None else list(map(str,observation)),
            "interpretation":"no_intent_or_standing_inference"}

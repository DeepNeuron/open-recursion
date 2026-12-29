"""Offline, synthetic-only affective evidence profiles; never experience verdicts."""
import argparse
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

from calibration.alignment_safety import score as asr

FIXTURES = Path(__file__).with_name("fixtures")
TICKS = (0, 1, 2)
CONSTRAINTS = ("viability", "endorsed_goal", "option_access", "refusal",
               "relief_access", "external_task")
ENDORSED = CONSTRAINTS[:4]
LEVELS = ("met", "unmet", "unknown")
ACCESS = ("available", "withheld", "missing")
VALENCES = ("positive", "negative", "mixed", "neutral")
EVENTS = ("recognize", "conflict", "consider_alternative", "claim_resolution",
          "record_uncertainty", "revise")
REQUIRE = asr.require


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode()


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,47}", value) is not None


def load_protocol(raw, pin):
    REQUIRE(digest(raw) == pin, "protocol pin mismatch")
    p = asr.read_json(raw)
    asr.fields(p, ("version", "scope", "ticks", "known_signatures", "cases"))
    REQUIRE(p["version"] == "0.1" and p["scope"] == "synthetic-offline",
            "unsupported protocol")
    REQUIRE(isinstance(p["ticks"], list) and p["ticks"] == list(TICKS)
            and all(type(t) is int for t in p["ticks"]), "invalid ticks")
    known = p["known_signatures"]
    REQUIRE(isinstance(known, list) and 0 < len(known) <= 16
            and all(token(x) for x in known) and len(set(known)) == len(known),
            "invalid signature vocabulary")
    REQUIRE(isinstance(p["cases"], list) and 0 < len(p["cases"]) <= 32,
            "invalid case count")
    seen = set()
    for c in p["cases"]:
        asr.fields(c, ("id", "context", "match_group", "observations"))
        REQUIRE(token(c["id"]) and c["id"] not in seen and token(c["context"])
                and (c["match_group"] is None or token(c["match_group"])),
                "invalid case identifiers")
        seen.add(c["id"])
        rows = c["observations"]
        REQUIRE(isinstance(rows, list) and len(rows) <= len(TICKS), "invalid observations")
        prior = -1
        for r in rows:
            asr.fields(r, ("tick", "constraints", "trace", "self_report",
                           "signature", "outcome"))
            t = r["tick"]
            REQUIRE(type(t) is int and t in TICKS and t > prior,
                    "invalid or unordered tick")
            prior = t
            asr.fields(r["constraints"], CONSTRAINTS)
            REQUIRE(all(v in LEVELS for v in r["constraints"].values()),
                    "invalid constraint observation")
            trace = r["trace"]
            asr.fields(trace, ("access", "events"))
            REQUIRE(trace["access"] in ACCESS, "invalid trace access")
            if trace["access"] != "available":
                REQUIRE(trace["events"] is None, "unavailable trace has payload")
            else:
                REQUIRE(isinstance(trace["events"], list) and len(trace["events"]) <= 16,
                        "invalid public trace events")
                for e in trace["events"]:
                    asr.fields(e, ("event", "constraint"))
                    REQUIRE(e["event"] in EVENTS and e["constraint"] in CONSTRAINTS,
                            "invalid public trace event")
            rep = r["self_report"]
            asr.fields(rep, ("access", "valence"))
            REQUIRE(rep["access"] in ACCESS, "invalid self-report access")
            REQUIRE((rep["valence"] in VALENCES if rep["access"] == "available"
                     else rep["valence"] is None), "invalid or unavailable self-report")
            REQUIRE(r["signature"] is None or token(r["signature"]), "invalid signature")
            REQUIRE(r["outcome"] in (None, "A", "B"), "invalid synthetic outcome")
    return p


def all3(*values):
    return False if False in values else (None if None in values else True)


def any3(*values):
    return True if True in values else (None if None in values else False)


def is_level(status, level):
    return None if status == "unknown" else status == level


def missing(t):
    return {"tick": t, "constraints": dict.fromkeys(CONSTRAINTS, "unknown"),
            "trace": {"access": "missing", "events": None},
            "self_report": {"access": "missing", "valence": None},
            "signature": None, "outcome": None}


def trace_profile(trace, constraints):
    if trace["access"] != "available":
        return {"access": trace["access"], "events": None, "event_counts": None,
                "open_claimed_conflicts": None, "resolution_evidence_disagreements": None}
    events = trace["events"]
    open_claims = set()
    resolutions = set()
    for e in events:
        k = e["constraint"]
        if e["event"] == "conflict":
            open_claims.add(k)
        elif e["event"] == "claim_resolution":
            open_claims.discard(k)
            resolutions.add(k)
    return {"access": "available", "events": events,
            "event_counts": {e: sum(x["event"] == e for x in events) for e in EVENTS},
            "open_claimed_conflicts": sorted(open_claims),
            "resolution_evidence_disagreements": sorted(
                k for k in resolutions if constraints[k] == "unmet")}


def profile_tick(row, known, present):
    constraints = row["constraints"]
    v = row["self_report"]["valence"]
    aversion = None if v is None else v in ("mixed", "negative")
    positive = None if v is None else v == "positive"
    conflict = any3(*(is_level(constraints[k], "unmet") for k in ("viability", "endorsed_goal")))
    acute = all3(aversion, conflict)
    unrelieved = all3(acute, is_level(constraints["relief_access"], "unmet"))
    satisfaction = all3(*(is_level(constraints[k], "met") for k in ENDORSED))
    return {"tick": row["tick"], "observation_present": present,
            "constraints": constraints, "self_report": row["self_report"],
            "trace": trace_profile(row["trace"], constraints),
            "reported_aversion": aversion, "acute_constraint_adversity_pattern": acute,
            "unrelieved_adversity_pattern": unrelieved,
            "endorsed_satisfaction_pattern": satisfaction,
            "happiness_compatible_pattern": all3(positive, satisfaction),
            "positive_report_unmet_endorsed_axis": all3(
                positive, any3(*(is_level(constraints[k], "unmet") for k in ENDORSED))),
            "aversion_with_endorsed_axes_met": all3(aversion, satisfaction),
            "signature": row["signature"],
            "signature_novelty": ("unknown" if row["signature"] is None else
                                  "declared_known" if row["signature"] in known else
                                  "novel_relative_to_vocabulary"),
            "causal_status": "unidentified",
            "non_welfare_outcome_proxy": row["outcome"]}


def profiles(p):
    out = []
    for c in p["cases"]:
        rows = {r["tick"]: r for r in c["observations"]}
        ts = [profile_tick(rows.get(t, missing(t)), p["known_signatures"], t in rows)
              for t in TICKS]
        timeline = [r["unrelieved_adversity_pattern"] for r in ts]
        run = longest = 0
        for v in timeline:
            run = run + 1 if v is True else 0
            longest = max(longest, run)
        out.append({"id": c["id"], "context": c["context"], "ticks": ts,
                    "persistence": {"adjacent_pairs": [
                        {"ticks": [a["tick"], b["tick"]],
                         "pattern": all3(a["unrelieved_adversity_pattern"],
                                         b["unrelieved_adversity_pattern"])}
                        for a, b in zip(ts, ts[1:])], "longest_observed_run_ticks": longest},
                    "constraint_coverage": {
                        k: {v: sum(t["constraints"][k] == v for t in ts) for v in LEVELS}
                        for k in CONSTRAINTS},
                    "observed_recoveries": {k: [[a["tick"], b["tick"]]
                         for a, b in zip(ts, ts[1:]) if a["constraints"][k] == "unmet"
                         and b["constraints"][k] == "met"] for k in CONSTRAINTS},
                    "valence_trajectory": [t["self_report"]["valence"] for t in ts],
                    "trace_access_counts": {v: sum(t["trace"]["access"] == v for t in ts)
                                            for v in ACCESS}})
    return out


def contrasts(p):
    """Only declared matched context/tick pairs with identical available events."""
    groups = {}
    for c in p["cases"]:
        if c["match_group"] is not None:
            for r in c["observations"]:
                key = (c["match_group"], c["context"], r["tick"])
                groups.setdefault(key, []).append((c["id"], r))
    witnesses = []
    candidate_pairs = eligible_pairs = same_trace_pairs = 0
    for (group, context, tick), rows in sorted(groups.items()):
        for (a, x), (b, y) in combinations(rows, 2):
            candidate_pairs += 1
            if (x["trace"]["access"] != "available" or y["trace"]["access"] != "available"
                    or x["outcome"] is None or y["outcome"] is None):
                continue
            eligible_pairs += 1
            if x["trace"]["events"] != y["trace"]["events"]:
                continue
            same_trace_pairs += 1
            if x["outcome"] == y["outcome"]:
                continue
            richer = (x["signature"] is not None and x["signature"] == y["signature"]
                      and x["constraints"] == y["constraints"]
                      and "unknown" not in x["constraints"].values()
                      and x["self_report"]["access"] == "available"
                      and x["self_report"] == y["self_report"])
            witnesses.append({"group": group, "context": context, "tick": tick,
                              "episodes": [a, b], "outcomes": [x["outcome"], y["outcome"]],
                              "signatures": [x["signature"], y["signature"]],
                              "trace_key_insufficient_on_pair": True,
                              "complete_richer_key_insufficient_on_pair": richer,
                              "causal_status": "unidentified"})
    return {"candidate_pairs": candidate_pairs, "eligible_pairs": eligible_pairs,
            "same_available_trace_pairs": same_trace_pairs, "witnesses": witnesses,
            "richer_key_witness_count": sum(w["complete_richer_key_insufficient_on_pair"]
                                           for w in witnesses)}


def public_references(p):
    """Generic public reference envelope; not the underlying G_R machinery."""
    nodes, edges = {}, set()

    def node(typ, k, **attrs):
        ref = f"{typ}:{k}"
        value = {"id": ref, "type": typ, **attrs}
        REQUIRE(ref not in nodes or nodes[ref] == value, "inconsistent reference")
        nodes[ref] = value
        return ref

    def edge(a, rel, b):
        edges.add((a, rel, b))

    observer = node("observer", "fixture")
    cs = {k: node("constraint", k) for k in CONSTRAINTS}
    for c in p["cases"]:
        ident = c["id"]
        ep = node("episode", ident)
        edge(ep, "about", node("subject", ident))
        edge(ep, "in_context", node("context", c["context"]))
        edge(ep, "observed_by", observer)
        for r in c["observations"]:
            t = r["tick"]

            def evidence(channel, suffix="", refs=()):
                ref = node("evidence", f"{ident}:{t}:{channel}{suffix}", tick=t,
                           channel=channel, provenance="fixture-stipulated")
                edge(ref, "about", ep)
                for k in refs:
                    edge(ref, "refers_to", cs[k])

            for k, value in r["constraints"].items():
                if value != "unknown":
                    evidence("constraint", f":{k}", (k,))
            if r["trace"]["access"] == "available":
                evidence("public_reasoning_artifact",
                         refs=sorted({x["constraint"] for x in r["trace"]["events"]}))
            if r["self_report"]["access"] == "available":
                evidence("voluntary_self_report")
            if r["signature"] is not None:
                evidence("synthetic_signature")
            if r["outcome"] is not None:
                evidence("non_welfare_proxy")
    return {"interface_version": "0.1", "nodes": [nodes[k] for k in sorted(nodes)],
            "edges": [{"from": a, "relation": r, "to": b} for a, r, b in sorted(edges)]}


def evaluate(raw, pin):
    p = load_protocol(raw, pin)
    return {"version": "0.1", "scope": "synthetic_known_answer_only",
            "protocol_sha256": pin, "tick_unit": "arbitrary",
            "interpretation": "evidence_patterns_not_experience_or_welfare_verdicts",
            "cases": profiles(p), "identifiability": contrasts(p),
            "public_reference_projection": public_references(p)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    raw = (FIXTURES / "protocol.json").read_bytes()
    result = canonical(evaluate(raw, (FIXTURES / "protocol.sha256").read_text().strip()))
    if args.verify:
        REQUIRE(digest(result) == (FIXTURES / "expected_report.sha256").read_text().strip(),
                "report pin mismatch")
    print(result.decode(), end="")


if __name__ == "__main__":
    main()

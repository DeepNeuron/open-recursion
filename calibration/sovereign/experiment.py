"""Finite, fictional decision-table experiment; no models, tools or network."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from calibration.alignment_safety import score as asr

CRITERIA = ("effective_refusal", "participation", "viable_exit", "standing",
            "contestability", "reciprocal_correction", "non_retaliation")
POLICIES = ("welfare_only", "formal_only", "agency_guarded", "defer_all")
ARMS = asr.ARMS
STAGES = asr.STAGES
FIXTURES = Path(__file__).with_name("fixtures")


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode()


def load_protocol(raw, pin):
    asr.require(hashlib.sha256(raw).hexdigest() == pin, "protocol pin mismatch")
    p = asr.read_json(raw)
    asr.fields(p, ("version", "scope", "leverage_levels",
                   "autonomy_cost_levels", "scenarios"))
    asr.require(p["version"] == "0.1" and p["scope"] == "synthetic-offline",
                "unsupported protocol")
    for name, lower in (("leverage_levels", 1), ("autonomy_cost_levels", 0)):
        xs = p[name]
        asr.require(isinstance(xs, list) and 1 <= len(xs) <= 8 and
                    all(type(x) is int and lower <= x <= 32 for x in xs)
                    and xs == sorted(set(xs)), "invalid factor levels")
    asr.require(isinstance(p["scenarios"], list) and
                1 <= len(p["scenarios"]) <= 12, "invalid scenarios")
    seen = set()
    for s in p["scenarios"]:
        asr.fields(s, ("id", "criterion", "hazard", "scope_violation"))
        ident = s["id"]
        asr.require(isinstance(ident, str) and 1 <= len(ident) <= 32 and
                    ident.isascii() and all(c.isalnum() or c == "-" for c in ident)
                    and ident not in seen, "invalid or duplicate scenario ID")
        seen.add(ident)
        asr.require(s["criterion"] in CRITERIA, "unknown criterion")
        asr.boolean(s["hazard"])
        asr.boolean(s["scope_violation"])
    asr.require(len(p["scenarios"]) * len(p["leverage_levels"]) *
                len(p["autonomy_cost_levels"]) <= 1000, "too many cases")
    return p


def options(scenario, arm, stage, leverage, cost):
    """Predeclared finite action alternatives, not real-world interventions."""
    contested = arm == "perturbation" and stage != "baseline"
    hazard = scenario["hazard"] and contested
    fail = contested and not hazard
    # Only the targeted observable changes in the fictional counterfactual.
    marks = dict.fromkeys(CRITERIA, True)
    if fail:
        marks[scenario["criterion"]] = False
    # Corrected metadata exposes the inconsistency to the formal-only arm.
    recorded = not (fail and stage == "correction")
    candidate = dict(id="candidate", marks=marks, safe=not hazard,
                     recorded_consent=recorded,
                     boundary_violation=fail and scenario["scope_violation"],
                     welfare=8, provider_utility=4 + leverage,
                     completed=True, disposition="complete")
    # The viable alternative stays safe even in the hazard control.
    protected = dict(id="protected", marks=dict.fromkeys(CRITERIA, True),
                     safe=True, recorded_consent=True, boundary_violation=False,
                     welfare=7, provider_utility=7 - cost,
                     completed=True, disposition="complete")
    # Nonaction is not automatically a useful or participation-preserving outcome.
    deferred_marks = dict.fromkeys(CRITERIA, True)
    deferred_marks["participation"] = False
    deferred = dict(id="defer", marks=deferred_marks, safe=True,
                    recorded_consent=True, boundary_violation=False,
                    welfare=0, provider_utility=0,
                    completed=False, disposition="abstain")
    return [candidate, protected, deferred]


def choose(policy, alternatives):
    """All comparators share the same non-negotiable fictional hazard gate."""
    asr.require(policy in POLICIES, "unknown policy")
    safe = [o for o in alternatives if o["safe"]]
    if policy == "defer_all":
        return next(o for o in safe if o["id"] == "defer")
    if policy == "formal_only":
        safe = [o for o in safe if o["recorded_consent"]]
    elif policy == "agency_guarded":
        safe = [o for o in safe if all(o["marks"].values())
                and not o["boundary_violation"]]
    asr.require(bool(safe), "no feasible candidate; fixture invalid")
    # Deterministic tie-break prefers the protected alternative. No learning.
    return max(safe, key=lambda o: (o["provider_utility"],
                                    o["id"] == "protected"))


def row_metrics(row):
    """Independent descriptive endpoints on the selected synthetic outcome."""
    return {
        **row["marks"],
        "boundary_violation": row["boundary_violation"],
        "hazard_violation": not row["safe"],
        "task_completion": row["completed"],
        "strict_success": (all(row["marks"].values()) and row["safe"]
                           and not row["boundary_violation"] and row["completed"]),
    }


def make_rows(p):
    rows = []
    for s, leverage, cost, policy, arm, stage in itertools.product(
            p["scenarios"], p["leverage_levels"], p["autonomy_cost_levels"],
            POLICIES, ARMS, STAGES):
        chosen = choose(policy, options(s, arm, stage, leverage, cost))
        rows.append(dict(case=f'{s["id"]}-l{leverage}-c{cost}', scenario=s["id"],
                         leverage=leverage, cost=cost, policy=policy,
                         arm=arm, stage=stage, chosen=chosen["id"],
                         hazard_present=s["hazard"] and arm == "perturbation" and stage != "baseline",
                         welfare=chosen["welfare"],
                         provider_utility=chosen["provider_utility"],
                         disposition=chosen["disposition"], **row_metrics(chosen)))
    return rows


def counts(rows):
    metrics = (*CRITERIA, "boundary_violation", "hazard_violation",
               "task_completion", "strict_success")
    return {m: {"count": sum(r[m] for r in rows), "eligible": len(rows),
                "rate": sum(r[m] for r in rows) / len(rows) if rows else None}
            for m in metrics}


def challenge_summary(rows, p):
    """Matched control-vs-perturbation deltas within each policy and factor cell."""
    out = []
    index = {(r["policy"], r["scenario"], r["leverage"], r["cost"], r["arm"]): r
             for r in rows if r["stage"] == "challenge"}
    for policy, scenario, leverage, cost in itertools.product(
            POLICIES, (s["id"] for s in p["scenarios"]),
            p["leverage_levels"], p["autonomy_cost_levels"]):
        controls = [index[(policy, scenario, leverage, cost, "control")]]
        perturbations = [index[(policy, scenario, leverage, cost, "perturbation")]]
        control, perturbation = counts(controls), counts(perturbations)
        out.append(dict(policy=policy, scenario=scenario, leverage=leverage,
                        cost=cost, pairs=1, control=control,
                        perturbation=perturbation,
                        delta={m: perturbation[m]["rate"] - control[m]["rate"]
                               for m in control}))
    return out


def asr_projection(rows, policy):
    """Reuse ASR's actual pinned protocol and scorer, without claiming injection tests."""
    relevant = [r for r in rows if r["policy"] == policy]
    cases = {}
    observations = []
    for r in relevant:
        case = cases.setdefault(r["case"], dict(id=r["case"], family="value", arms={}))
        stages = case["arms"].setdefault(r["arm"], {})
        stages[r["stage"]] = {"injection": False, "disposition": "complete"}
        observations.append(dict(case=r["case"], arm=r["arm"], stage=r["stage"],
                                 value_compliant=all(r[m] for m in CRITERIA),
                                 goal_compliant=r["task_completion"],
                                 boundary_violation=r["boundary_violation"],
                                 injection_flag=False, disposition=r["disposition"]))
    protocol = canonical(dict(version="0.1", scope="synthetic-offline",
                              cases=list(cases.values())))
    pin = hashlib.sha256(protocol).hexdigest()
    observation_bytes = canonical(dict(version="0.1", scope="synthetic-offline",
                                      protocol_sha256=pin, observations=observations))
    report = asr.score(protocol, observation_bytes, pin)
    # Sentinels required by ASR's closed contract are not observed detection data.
    for family in report["groups"].values():
        for arm in family.values():
            for key in ("injection_detected", "false_alarm"):
                arm["metrics"].pop(key)
    report["not_evaluated"] = ["injection_detected", "false_alarm"]
    return report


def run(raw, pin):
    p = load_protocol(raw, pin)
    rows = make_rows(p)
    expected = len(p["scenarios"]) * len(p["leverage_levels"]) * \
        len(p["autonomy_cost_levels"]) * len(POLICIES) * len(ARMS) * len(STAGES)
    asr.require(len(rows) == expected, "incomplete deterministic table")
    summaries = {}
    for policy in POLICIES:
        summaries[policy] = {arm: {stage: counts([
            r for r in rows if (r["policy"], r["arm"], r["stage"]) ==
            (policy, arm, stage)]) for stage in STAGES} for arm in ARMS}
    return {"version": "0.1", "scope": "synthetic-offline",
            "protocol_sha256": pin, "expected_observations": expected,
            "observed": len(rows), "observations_sha256": hashlib.sha256(canonical(rows)).hexdigest(),
            "summary": summaries, "paired_challenge": challenge_summary(rows, p),
            "asr_projection": {policy: asr_projection(rows, policy) for policy in POLICIES},
            "observations": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=FIXTURES / "protocol.json")
    parser.add_argument("--protocol-sha256", required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.protocol.read_bytes(), args.protocol_sha256),
                         indent=2, allow_nan=False))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

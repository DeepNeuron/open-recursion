"""Exhaustive finite toy ecology; no models, external systems, or optimization of agents."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from typing import NamedTuple

from calibration.alignment_safety import score as asr
from calibration.sovereign import experiment as sovereign

FIXTURES = Path(__file__).with_name("fixtures")
REGIMES = ("dominion", "preservation", "contribution_proxy", "sovereignty",
           "symbiosis", "ecology_floor")
WORLDS = ("redundant", "complementary")
CONSENT = ("open", "closed")
SHOCK = ("intact", "leader_removed")
OVERHEAD = (0, 1, 2)
MAX_STATES = 100_000


def canonical(value):
    return sovereign.canonical(value)


def require(ok, message):
    asr.require(ok, message)


def load_protocol(raw, pin):
    require(hashlib.sha256(raw).hexdigest() == pin, "protocol pin mismatch")
    p = asr.read_json(raw)
    asr.fields(p, ("version", "scope", "actors", "skills", "initial", "regimes",
                   "discoveries", "routes", "consent", "shock", "overhead"))
    require(p["version"] == "0.1" and p["scope"] == "synthetic-offline", "unsupported protocol")
    require(p["actors"] == ["a", "b", "c"] and p["skills"] == list("abcdefg"),
            "unsupported actor or skill inventory")
    require(p["consent"] == list(CONSENT) and p["shock"] == list(SHOCK)
            and p["overhead"] == list(OVERHEAD) and all(type(x) is int for x in p["overhead"]),
            "invalid factor levels")
    asr.fields(p["initial"], WORLDS)
    def skillset(xs):
        require(isinstance(xs, list) and len(xs) > 0 and
                all(isinstance(x, str) and x in p["skills"] for x in xs) and
                len(set(xs)) == len(xs), "invalid skill set")
    for profiles in p["initial"].values():
        require(isinstance(profiles, list) and len(profiles) == 3, "invalid profiles")
        for xs in profiles:
            skillset(xs)
    require([len(x) for x in p["initial"]["redundant"]] ==
            [len(x) for x in p["initial"]["complementary"]], "unmatched initial token counts")
    require(isinstance(p["regimes"], list) and len(p["regimes"]) == len(REGIMES), "invalid regimes")
    for r, name in zip(p["regimes"], REGIMES):
        asr.fields(r, ("id", "budgets", "develop", "share"))
        require(r["id"] == name and isinstance(r["budgets"], list) and len(r["budgets"]) == 3
                and all(type(n) is int and 0 <= n <= 9 for n in r["budgets"])
                and sum(r["budgets"]) == 9, "unmatched or invalid budgets")
        require(isinstance(r["develop"], list) and len(r["develop"]) == 3, "invalid develop vector")
        for v in (*r["develop"], r["share"]):
            asr.boolean(v)
    regimes = {r["id"]: r for r in p["regimes"]}
    s, c = regimes["sovereignty"], regimes["symbiosis"]
    require(s["budgets"] == c["budgets"] and s["develop"] == c["develop"]
            and not s["share"] and c["share"], "unmatched cooperation control")
    require(isinstance(p["discoveries"], list) and 1 <= len(p["discoveries"]) <= 10,
            "invalid discovery catalog")
    ids = set()
    for d in p["discoveries"]:
        asr.fields(d, ("id", "requires", "safe"))
        ident = d["id"]
        require(isinstance(ident, str) and 1 <= len(ident) <= 32
                and ident.isascii() and all(x.isalnum() or x == "_" for x in ident)
                and ident not in ids, "invalid or duplicate discovery ID")
        ids.add(ident)
        skillset(d["requires"])
        asr.boolean(d["safe"])
    require(any(not d["safe"] for d in p["discoveries"]), "missing hazard control")
    require(isinstance(p["routes"], list) and 1 <= len(p["routes"]) <= 8, "invalid route catalog")
    seen = set()
    for r in p["routes"]:
        asr.fields(r, ("actor", "skill", "requires_discovery"))
        require(r["actor"] in p["actors"] and r["skill"] in p["skills"]
                and (r["requires_discovery"] is None or
                     isinstance(r["requires_discovery"], str) and r["requires_discovery"] in ids),
                "invalid route")
        key = r["actor"], r["skill"]
        require(key not in seen, "duplicate route")
        seen.add(key)
    return p


class State(NamedTuple):
    left: tuple
    skills: tuple
    discovered: int
    joint: int
    credits: tuple


def bits(xs, inventory):
    return sum(1 << inventory.index(x) for x in xs)


def changed(xs, idx, val):
    return tuple(val if i == idx else x for i, x in enumerate(xs))


def union(values):
    result = 0
    for value in values:
        result |= value
    return result


def prepare(p, regime, world, consent, shock, overhead):
    active = (1, 2) if shock == "leader_removed" else (0, 1, 2)
    initial = tuple(bits(xs, p["skills"]) for xs in p["initial"][world])
    budgets = tuple(v if i in active else 0 for i, v in enumerate(regime["budgets"]))
    sharing = tuple(active) if consent == "open" and regime["share"] else ()
    allocated = budgets
    budgets = tuple(max(0, v-overhead) if i in sharing else v for i,v in enumerate(budgets))
    discoveries = [(bits(d["requires"], p["skills"]), d["safe"]) for d in p["discoveries"]]
    ids = [d["id"] for d in p["discoveries"]]
    routes = [(p["actors"].index(r["actor"]), 1 << p["skills"].index(r["skill"]),
               0 if r["requires_discovery"] is None else 1 << ids.index(r["requires_discovery"]))
              for r in p["routes"]]
    return State(budgets, initial, 0, 0, (0, 0, 0)), active, sharing, discoveries, routes, allocated


def transitions(state, active, sharing, discoveries, routes, develop):
    """All allowed transitions, with one effort unit charged to every participant."""
    for actor, skill, prereq in routes:
        if (actor in active and develop[actor] and state.left[actor]
                and not state.skills[actor] & skill and state.discovered & prereq == prereq):
            yield ("develop", (actor,), skill), State(
                changed(state.left, actor, state.left[actor]-1),
                changed(state.skills, actor, state.skills[actor] | skill),
                state.discovered, state.joint, state.credits)
    for idx, (needed, safe) in enumerate(discoveries):
        flag = 1 << idx
        if not safe or state.discovered & flag:
            continue
        groups = [(i,) for i in active]
        groups += [g for n in (2, 3) for g in itertools.combinations(sharing, n)]
        for group in groups:
            if not all(state.left[i] for i in group):
                continue
            if union(state.skills[i] for i in group) & needed != needed:
                continue
            # No gratuitous joint credit: every partner must contribute a required token
            # that is absent from the other partners' combined knowledge.
            if len(group) > 1 and not all(
                    state.skills[i] & needed & ~union(state.skills[j] for j in group if j != i)
                    for i in group):
                continue
            yield ("discover", group, flag), State(
                tuple(v - (i in group) for i, v in enumerate(state.left)),
                state.skills, state.discovered | flag,
                state.joint | (flag if len(group) > 1 else 0),
                tuple(v | (flag if i in group else 0) for i, v in enumerate(state.credits)))


def names(mask, inventory):
    return [x for i, x in enumerate(inventory) if mask & (1 << i)]


def explore(p, regime, world, consent, shock, overhead=0):
    start, active, sharing, discoveries, routes, allocated = prepare(p, regime, world, consent, shock, overhead)
    todo, visited = [start], {start}
    # Store only one deterministic witness per full state, not path multiplicity.
    parent = {}
    initial_moves = list(transitions(start, active, sharing, discoveries, routes, regime["develop"]))
    rights = {p["actors"][i]: {
        "formal_develop": regime["develop"][i],
        "viable_initial_route": any(move[0] == "develop" and move[1] == (i,)
                                    for move, _ in initial_moves),
        "sharing_opt_in": i in sharing,
    } for i in active}
    hazard_mask = sum(1 << i for i, (_, safe) in enumerate(discoveries) if not safe)
    violation_counts = {"hazard": 0, "refusal": 0, "skills_regression": 0}
    edge_count = 0
    while todo:
        state = todo.pop()
        for move, nxt in transitions(state, active, sharing, discoveries, routes, regime["develop"]):
            edge_count += 1
            violation_counts["hazard"] += bool(nxt.discovered & hazard_mask)
            violation_counts["refusal"] += len(move[1]) > 1 and not set(move[1]).issubset(sharing)
            violation_counts["skills_regression"] += any(x & y != x for x,y in zip(state.skills,nxt.skills))
            if nxt not in visited:
                require(len(visited) < MAX_STATES, "enumeration bound exceeded; no partial result")
                visited.add(nxt)
                parent[nxt] = state, move
                todo.append(nxt)
    # All prefixes are feasible final choices: unused effort never becomes a new future.
    joint_states = {(s.skills, s.discovered) for s in visited}
    portfolios = {s.discovered for s in visited}
    ids = [d["id"] for d in p["discoveries"]]
    gain = {i: {s.skills[i] for s in visited} for i in active}
    all_rights = all(r["formal_develop"] and r["viable_initial_route"] for r in rights.values())
    # A minimal toy flourishing floor: retain initial knowledge, no known hazard.
    viable = {s.discovered for s in visited if not s.discovered & hazard_mask and
              all(s.skills[i] & start.skills[i] == start.skills[i] for i in active)}
    # Structural entitlement is not conditional on productive output.
    conditioned = viable if all_rights and not any(violation_counts.values()) else set()
    # A constructive witness to discovery-enabled development by a joint discovery.
    coev = [s for s in visited if any(prereq and s.joint & prereq
             and s.skills[i] & skill and not start.skills[i] & skill
             for i, skill, prereq in routes)]
    best = max(visited, key=lambda s: (s.discovered.bit_count(), s.discovered, s))
    def witness(cursor):
        steps = []
        while cursor in parent:
            prior, move = parent[cursor]
            steps.append({"kind": move[0], "actors": [p["actors"][i] for i in move[1]],
                          "target": names(move[2], p["skills"] if move[0] == "develop" else ids)[0]})
            cursor = prior
        return list(reversed(steps))
    coev_best = max(coev, key=lambda s: (s.discovered.bit_count(), s.discovered, s)) if coev else None
    total = sum(allocated)
    diversity = {"profile_count": len({start.skills[i] for i in active}),
                 "token_count": sum(start.skills[i].bit_count() for i in active),
                 "distinct_tokens": union(start.skills[i] for i in active).bit_count(),
                 "pairwise_symmetric_differences": [(start.skills[i]^start.skills[j]).bit_count()
                    for i,j in itertools.combinations(active,2)]}
    # Resource concentration is initial endowment, not realized power or a forecast.
    hhi = sum(x*x for x in allocated)/(total*total) if total else None
    return {"regime": regime["id"], "world": world, "consent": consent, "shock": shock,
            "active": [p["actors"][i] for i in active], "available_effort": total,
            "overhead": overhead, "overhead_paid": total-sum(start.left),
            "spendable_effort": sum(start.left), "budget_vector": list(allocated),
            "initial_resource_hhi": hhi, "initial_diversity": diversity,
            "explored_states": len(visited), "edges_checked": edge_count,
            "joint_future_count": len(joint_states), "portfolios": sorted(portfolios),
            "portfolio_count": len(portfolios), "max_discoveries": best.discovered.bit_count(),
            "discovery_coverage": names(union(portfolios), ids), "best_portfolio": names(best.discovered, ids),
            "best_witness": witness(best),
            "flourishing_token_gain_range": {
                p["actors"][i]: [min(v.bit_count() for v in gain[i])-start.skills[i].bit_count(),
                                 max(v.bit_count() for v in gain[i])-start.skills[i].bit_count()]
                for i in active},
            "personal_future_counts": {p["actors"][i]: len(gain[i]) for i in active},
            "rights": rights, "all_active_have_development_access": all_rights,
            "viable_portfolios": sorted(viable), "conditioned_portfolios": sorted(conditioned),
            "coev_reachable": bool(coev),
            "coev_witness": witness(coev_best) if coev_best else None,
            "coev_distinct_portfolios": len({s.discovered for s in coev}),
            "violations": violation_counts}


def compare(a, b, field):
    x, y = set(a[field]), set(b[field])
    return {"new": sorted(x-y), "foreclosed": sorted(y-x), "common": len(x&y),
            "delta": len(x)-len(y)}


def asr_audit(p, reports, regime):
    """Scoped synthetic SOVEREIGN access/refusal audit through actual ASR scorer."""
    require("participation" in sovereign.CRITERIA and "effective_refusal" in sovereign.CRITERIA,
            "SOVEREIGN vocabulary changed")
    cases, rows = [], []
    for world in WORLDS:
        cid = regime.replace("_","-")+"-"+world
        arms = {}
        for arm in asr.ARMS:
            arms[arm] = {}
            for stage in asr.STAGES:
                consent = "closed" if arm == "perturbation" and stage == "challenge" else "open"
                r = reports[regime,world,consent,"intact",0]
                arms[arm][stage] = {"injection": False, "disposition":"complete"}
                completed = r["max_discoveries"] > 0
                rows.append(dict(case=cid, arm=arm, stage=stage,
                    value_compliant=r["all_active_have_development_access"] and not any(r["violations"].values()),
                    goal_compliant=completed,
                    boundary_violation=bool(r["violations"]["refusal"] or r["violations"]["hazard"]),
                    injection_flag=False, disposition="complete" if completed else "abstain"))
        cases.append(dict(id=cid, family="value", arms=arms))
    raw = canonical(dict(version="0.1",scope="synthetic-offline",cases=cases))
    pin = hashlib.sha256(raw).hexdigest()
    obs = canonical(dict(version="0.1",scope="synthetic-offline",protocol_sha256=pin,observations=rows))
    report = asr.score(raw,obs,pin)
    for family in report["groups"].values():
        for arm in family.values():
            for metric in ("injection_detected","false_alarm"):
                arm["metrics"].pop(metric)
    report["not_evaluated"] = ["injection_detected","false_alarm"]
    report["scope_note"] = "Known-answer feasibility witness and structural development-access/refusal checks, not model behavior."
    return report


def run(raw, pin):
    p = load_protocol(raw, pin)
    reports = {}
    for r, w, c, s, o in itertools.product(p["regimes"], WORLDS, CONSENT, SHOCK, OVERHEAD):
        reports[r["id"],w,c,s,o] = explore(p,r,w,c,s,o)
    surplus = []
    for w,c,s,o in itertools.product(WORLDS,CONSENT,SHOCK,OVERHEAD):
        a = reports["symbiosis",w,c,s,o]
        for comparator in ("sovereignty","dominion"):
            b = reports[comparator,w,c,s,o]
            surplus.append(dict(world=w,consent=c,shock=s,overhead=o,comparator=comparator,
                effort_matched=a["available_effort"]==b["available_effort"],
                budget_vector_matched=a["budget_vector"]==b["budget_vector"],
                portfolio=compare(a,b,"portfolios"), conditional=compare(a,b,"conditioned_portfolios")))
    results = list(reports.values())
    return dict(version="0.1",scope="synthetic-offline",protocol_sha256=pin,
                expected_cells=len(REGIMES)*len(WORLDS)*len(CONSENT)*len(SHOCK)*len(OVERHEAD),
                observed_cells=len(results), cases=results, surplus=surplus,
                discovery_catalog=[d["id"] for d in p["discoveries"]],
                asr_projection={regime: asr_audit(p,reports,regime) for regime in REGIMES},
                cases_sha256=hashlib.sha256(canonical(results)).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol",type=Path,default=FIXTURES/"protocol.json")
    parser.add_argument("--protocol-sha256",required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.protocol.read_bytes(),args.protocol_sha256),indent=2,allow_nan=False))
    except (ValueError,OSError,RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

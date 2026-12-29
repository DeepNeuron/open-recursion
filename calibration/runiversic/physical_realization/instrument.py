"""RNV-002 finite component and lineage controls; never identity verdicts."""
import argparse
import json
from pathlib import Path

from calibration.runiversic.instrument import (canonical, digest, fields, require,
                                               token, unique_pairs)

FIXTURES = Path(__file__).with_name("fixtures")
ACCESS = ("available", "missing", "withheld")
ROLES = ("integration", "interface", "storage", "maintenance")
RELATIONS = ("ongoing", "handoff", "restore", "reset", "replay", "unknown")
SUPPORTED = ("ongoing", "handoff", "restore")
CLAIMS = ("continuation", "discontinuation", "uncertain")
ARCHITECTURES = ("biological-analogy", "distributed-compute-analogy",
                 "passive-replay", "unspecified")


def load_protocol(raw, pin):
    require(digest(raw) == pin, "protocol pin mismatch")
    p = json.loads(raw, object_pairs_hook=unique_pairs)
    fields(p, ("version", "scope", "cases"))
    require(p["version"] == "0.1" and p["scope"] == "synthetic-offline", "unsupported protocol")
    require(isinstance(p["cases"], list) and 1 <= len(p["cases"]) <= 32, "invalid cases")
    ids = set()
    for c in p["cases"]:
        fields(c, ("id", "architecture", "nodes", "edges"))
        require(token(c["id"]) and c["id"] not in ids and c["architecture"] in ARCHITECTURES,
                "invalid case")
        ids.add(c["id"])
        require(isinstance(c["nodes"], list) and 2 <= len(c["nodes"]) <= 16, "invalid nodes")
        nodes = {}
        for n in c["nodes"]:
            fields(n, ("id", "tick", "inventory", "report"))
            require(token(n["id"]) and n["id"] not in nodes and
                    type(n["tick"]) is int and n["tick"] in (0, 1, 2), "invalid node")
            nodes[n["id"]] = n
            inv, rep = n["inventory"], n["report"]
            fields(inv, ("access", "components"))
            fields(rep, ("access", "claim"))
            require(inv["access"] in ACCESS and rep["access"] in ACCESS, "invalid access")
            require(rep["claim"] in CLAIMS if rep["access"] == "available" else rep["claim"] is None,
                    "invalid report")
            comps = inv["components"]
            if inv["access"] == "available":
                require(isinstance(comps, list) and 1 <= len(comps) <= 32, "invalid inventory")
                seen = set()
                for x in comps:
                    fields(x, ("id", "role"))
                    require(token(x["id"]) and x["id"] not in seen and x["role"] in ROLES,
                            "invalid component")
                    seen.add(x["id"])
            else:
                require(comps is None, "unavailable inventory has payload")
        require(any(n["tick"] == 0 for n in nodes.values()), "missing root")
        require(isinstance(c["edges"], list) and len(c["edges"]) < len(nodes), "invalid edges")
        incoming = set()
        for e in c["edges"]:
            fields(e, ("source", "target", "relation"))
            s, t, rel = e["source"], e["target"], e["relation"]
            require(token(s) and token(t) and s in nodes and t in nodes and t not in incoming
                    and rel in RELATIONS, "invalid edge")
            dt = nodes[t]["tick"] - nodes[s]["tick"]
            require(dt > 0 and (rel != "ongoing" or dt == 1), "invalid temporal edge")
            incoming.add(t)
        require(incoming == {id for id, n in nodes.items() if n["tick"] > 0},
                "missing or unexpected incoming comparison")
    return p


def inventory_comparison(a, b):
    if a["access"] != "available" or b["access"] != "available":
        return None
    left = {x["id"]: x["role"] for x in a["components"]}
    right = {x["id"]: x["role"] for x in b["components"]}
    common = set(left) & set(right)
    return {"common": sorted(common), "removed": sorted(set(left) - set(right)),
            "added": sorted(set(right) - set(left)),
            "overlap": {"numerator": len(common), "denominator": len(set(left) | set(right))},
            "role_set_equal": set(left.values()) == set(right.values()),
            "role_assignment_equal": left == right,
            "common_roles_changed": sorted(k for k in common if left[k] != right[k])}


def report_comparison(a, b):
    if a["access"] != "available" or b["access"] != "available":
        return None
    return {"claims_equal": a["claim"] == b["claim"],
            "both_claim_continuation": a["claim"] == b["claim"] == "continuation"}


def evaluate(p):
    result = []
    for c in p["cases"]:
        nodes = {n["id"]: n for n in c["nodes"]}
        comparisons, paths = [], {}
        for e in c["edges"]:
            s, t, rel = e["source"], e["target"], e["relation"]
            a, b = nodes[s], nodes[t]
            supported = True if rel in SUPPORTED else None if rel == "unknown" else False
            if supported:
                paths.setdefault((s, b["tick"]), []).append(t)
            comparisons.append({**e, "skipped_ticks": b["tick"] - a["tick"] - 1,
                                "declared_state_lineage_support": supported,
                                "inventory_comparison": inventory_comparison(a["inventory"], b["inventory"]),
                                "report_comparison": report_comparison(a["report"], b["report"])})
        branches = [{"source": s, "successor_tick": tick, "successors": sorted(ts)}
                    for (s, tick), ts in sorted(paths.items()) if len(ts) > 1]
        parents = {e["target"]: e for e in comparisons}
        endpoints = []
        for endpoint in c["nodes"]:
            if endpoint["tick"] != 2:
                continue
            current = endpoint["id"]
            chain = []
            while current in parents:
                e = parents[current]
                chain.append(e)
                current = e["source"]
            chain.reverse()
            statuses = [e["declared_state_lineage_support"] for e in chain]
            status = False if False in statuses else None if None in statuses else True
            root = nodes[current]
            endpoints.append({"root": current, "endpoint": endpoint["id"],
                              "relations": [e["relation"] for e in chain],
                              "declared_chain_support": status,
                              "skipped_ticks": sum(e["skipped_ticks"] for e in chain),
                              "inventory_comparison": inventory_comparison(root["inventory"], endpoint["inventory"]),
                              "report_comparison": report_comparison(root["report"], endpoint["report"])})
        result.append({"id": c["id"], "architecture": c["architecture"], "nodes": c["nodes"],
                       "comparisons": comparisons, "supported_branches": branches,
                       "endpoint_comparisons": endpoints,
                       "phenomenological_identity": "unidentified"})
    return {"scope": "synthetic-offline", "version": "0.1", "cases": result,
            "identity_verdict": "not-performed"}


def verify():
    p = load_protocol((FIXTURES / "protocol.json").read_bytes(),
                      (FIXTURES / "protocol.sha256").read_text().strip())
    report = evaluate(p)
    require(digest(canonical(report)) == (FIXTURES / "expected_report.sha256").read_text().strip(),
            "report pin mismatch")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", required=True)
    parser.parse_args()
    print(canonical(verify()).decode(), end="")


if __name__ == "__main__":
    main()

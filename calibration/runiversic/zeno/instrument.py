"""RNV-003 finite exact observational equivalence controls, never experience verdicts."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path

from calibration.runiversic.instrument import canonical, digest, fields, require, token, unique_pairs

FIXTURES = Path(__file__).with_name("fixtures")
ACCESS = ("available", "missing", "withheld")
SCHEDULES = {"endpoints": (Fraction(0), Fraction(1)),
             "refined": (Fraction(0), Fraction(1, 2), Fraction(1))}


def valid_poly(p):
    return isinstance(p, list) and 1 <= len(p) <= 5 and all(
        type(c) is int and abs(c) <= 100 for c in p) and (len(p) == 1 or p[-1] != 0)


def difference(x, y):
    n = max(len(x), len(y))
    r = [(x[i] if i < len(x) else 0) - (y[i] if i < len(y) else 0) for i in range(n)]
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def derivative(p):
    return [i * p[i] for i in range(1, len(p))] or [0]


def at(p, t):
    a = Fraction(0)
    for c in reversed(p):
        a = a * t + c
    return a


def rational(f):
    return [f.numerator, f.denominator]


def load_protocol(raw, pin):
    require(digest(raw) == pin, "protocol pin mismatch")
    p = json.loads(raw, object_pairs_hook=unique_pairs)
    fields(p, ("version", "scope", "dichotomy_steps", "cases"))
    require(p["version"] == "0.1" and p["scope"] == "synthetic-offline"
            and type(p["dichotomy_steps"]) is int and p["dichotomy_steps"] == 8, "unsupported protocol")
    require(isinstance(p["cases"], list) and 1 <= len(p["cases"]) <= 48, "invalid cases")
    seen, groups = set(), {}
    for c in p["cases"]:
        fields(c, ("id", "group", "world", "observer", "schedule", "inventory", "access", "claim"))
        require(token(c["id"]) and c["id"] not in seen and token(c["group"]), "invalid id")
        seen.add(c["id"])
        require(valid_poly(c["world"]) and valid_poly(c["observer"]), "invalid polynomial")
        require(isinstance(c["schedule"], str) and c["schedule"] in SCHEDULES, "invalid schedule")
        require(isinstance(c["inventory"], list) and len(c["inventory"]) == len(SCHEDULES[c["schedule"]])
                and all(token(i) for i in c["inventory"]), "invalid inventory")
        fields(c["access"], ("anchor", "derivative", "boundary"))
        require(all(v in ACCESS for v in c["access"].values()), "invalid access")
        require(c["claim"] in ("continuation", "discontinuation", "uncertain"), "invalid claim")
        key = (c["schedule"], c["access"])
        require(c["group"] not in groups or groups[c["group"]] == key, "unmatched schedule/access")
        groups[c["group"]] = key
    return p


def channel(access, payload):
    return {"access": access, "payload": payload if access == "available" else None}


def observe(c):
    ts = SCHEDULES[c["schedule"]]
    rel = difference(c["world"], c["observer"])
    return {"sample_times": [rational(t) for t in ts],
            "relative_position": [rational(at(rel, t)) for t in ts],
            "claim": c["claim"],
            "relative_derivative": channel(c["access"]["derivative"], [rational(at(derivative(rel), t)) for t in ts]),
            "external_anchor": channel(c["access"]["anchor"], [rational(at(c["observer"], t)) for t in ts]),
            "inventory": channel(c["access"]["boundary"], c["inventory"])}


def targets(a, b):
    return {"relative_polynomial": difference(a["world"], a["observer"]) != difference(b["world"], b["observer"]),
            "observer_polynomial": a["observer"] != b["observer"],
            "inventory_sequence": a["inventory"] != b["inventory"]}


def evaluate(p):
    obs = {c["id"]: observe(c) for c in p["cases"]}
    pairs = []
    for a, b in combinations(p["cases"], 2):
        if a["group"] != b["group"]:
            continue
        x, y = obs[a["id"]], obs[b["id"]]
        pos = all(x[k] == y[k] for k in ("sample_times", "relative_position", "claim"))
        rich = x == y
        diff = targets(a, b)
        pairs.append({"left": a["id"], "right": b["id"], "group": a["group"],
                      "position_key_equal": pos, "rich_key_equal": rich,
                      "stipulated_target_differences": diff,
                      "position_witnesses": [k for k, v in diff.items() if pos and v],
                      "rich_witnesses": [k for k, v in diff.items() if rich and v]})
    partial = [{"n": n, "partial_sum": rational(1 - Fraction(1, 2**n)),
                "residual": rational(Fraction(1, 2**n))} for n in range(1, p["dichotomy_steps"] + 1)]
    return {"version": "0.1", "scope": "synthetic-offline",
            "cases": [{"id": c["id"], "group": c["group"], "observations": obs[c["id"]]} for c in p["cases"]],
            "pairs": pairs, "dichotomy": partial, "continuous_model_limit": [1, 1],
            "phenomenological_identity": "unidentified"}


def verify():
    p = load_protocol((FIXTURES / "protocol.json").read_bytes(),
                      (FIXTURES / "protocol.sha256").read_text().strip())
    r = evaluate(p)
    require(digest(canonical(r)) == (FIXTURES / "expected_report.sha256").read_text().strip(), "report pin mismatch")
    return r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", required=True)
    parser.parse_args()
    print(canonical(verify()).decode(), end="")


if __name__ == "__main__":
    main()

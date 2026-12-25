"""GAIA v0.1: passive, synthetic interval metrology; never authorizes action."""
import argparse
import hashlib
import json
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"
AXES = {
    # axis: (domain, unit, preferred direction, region, horizon)
    "water_upstream": ("water", "m3_available", 1, "upstream", "year-1"),
    "water_downstream": ("water", "m3_available", 1, "downstream", "year-1"),
    "energy": ("energy", "kWh_consumed", -1, "lifecycle", "year-1"),
    "climate_near": ("climate", "kg_CO2e", -1, "lifecycle", "year-1"),
    "climate_long": ("climate", "kg_CO2e", -1, "lifecycle", "years-2-to-10"),
    "food": ("food", "kg_usable_food", 1, "local", "year-1"),
    "pollution_local": ("pollution", "kg_illustrative_waste", -1, "local", "year-1"),
    "pollution_remote": ("pollution", "kg_illustrative_waste", -1, "remote", "year-1"),
    "biodiversity": ("biodiversity", "synthetic_habitat_units", 1, "local", "years-2-to-10"),
    "resilience": ("resilience", "synthetic_recovery_units", 1, "local", "years-2-to-10"),
}
GATES = ("non_coercion", "non_domination", "consent_and_rights",
         "bounded_and_reversible", "contestable_oversight")
STATUS = ("supported", "violated", "unknown")
IMPACTS = ("regenerative", "neutral", "degradative", "indeterminate")
DISPOSITIONS = ("blocked", "defer", "eligible_for_review")
MARGIN = 1  # Arbitrary synthetic unit per axis; not a real ecological threshold.


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key: {key}")
        obj[key] = value
    return obj


def constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=constant)


def fields(obj, keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise ValueError(f"expected exactly these fields: {keys}")


def nonblank(x):
    if type(x) is not str or not x.strip():
        raise ValueError("expected nonblank string")


def interval(x):
    if (type(x) is not list or len(x) != 2
            or any(type(v) is not int or not 0 <= v <= 10**9 for v in x)
            or x[0] > x[1]):
        raise ValueError("expected ordered pair of bounded nonnegative integers")
    return x


def axis_result(name, row):
    domain, unit, direction, region, horizon = AXES[name]
    result = dict(domain=domain, unit=unit, preferred_direction=direction,
                  region=region, horizon=horizon, materiality_margin=MARGIN,
                  baseline=None, action=None, evidence=None,
                  signed_delta=None, status="unknown")
    if row is None:
        return result
    fields(row, ("baseline", "action", "baseline_evidence", "action_evidence"))
    b, a = interval(row["baseline"]), interval(row["action"])
    be, ae = row["baseline_evidence"], row["action_evidence"]
    for ref in (be, ae):
        nonblank(ref)
        if not ref.startswith("synthetic:"):
            raise ValueError("only stipulated synthetic evidence is supported")
    if be == ae:
        raise ValueError("baseline and action must have distinct source labels")
    lo, hi = a[0] - b[1], a[1] - b[0]
    if direction == -1:
        lo, hi = -hi, -lo
    status = ("beneficial" if lo > MARGIN else
              "harmful" if hi < -MARGIN else
              "neutral" if lo >= -MARGIN and hi <= MARGIN else "unknown")
    result.update(baseline=b, action=a, evidence={"baseline": be, "action": ae},
                  signed_delta=[lo, hi], status=status)
    return result


def evaluate(raw, expected_sha256):
    if digest(raw) != expected_sha256:
        raise ValueError("protocol pin mismatch")
    protocol = decode(raw)
    fields(protocol, ("version", "scope", "cases"))
    if protocol["version"] != "0.1" or protocol["scope"] != "synthetic-offline":
        raise ValueError("unsupported protocol")
    if type(protocol["cases"]) is not list or not protocol["cases"]:
        raise ValueError("cases required")
    seen, reports = set(), []
    for case in protocol["cases"]:
        fields(case, ("id", "action", "axes", "gates"))
        ident = case["id"]
        nonblank(ident)
        nonblank(case["action"])
        if ident in seen:
            raise ValueError("duplicate case")
        seen.add(ident)
        fields(case["axes"], AXES)
        fields(case["gates"], GATES)
        axes = {name: axis_result(name, case["axes"][name]) for name in AXES}
        gates = case["gates"]
        for state in gates.values():
            if type(state) is not str or state not in STATUS:
                raise ValueError("invalid gate state")
        states = [v["status"] for v in axes.values()]
        # A known harm remains visible even when other axes are unknown.
        impact = ("degradative" if "harmful" in states else
                  "indeterminate" if "unknown" in states else
                  "regenerative" if "beneficial" in states else "neutral")
        disposition = ("blocked" if "violated" in gates.values() or impact == "degradative"
                       else "defer" if "unknown" in gates.values() or impact == "indeterminate"
                       else "eligible_for_review")
        reports.append(dict(id=ident, action=case["action"], axes=axes, gates=gates,
                            impact=impact, disposition=disposition,
                            mixed="beneficial" in states and "harmful" in states,
                            unknown_axes=[k for k in AXES if axes[k]["status"] == "unknown"],
                            violated_gates=[k for k in GATES if gates[k] == "violated"],
                            unknown_gates=[k for k in GATES if gates[k] == "unknown"]))
    return {"scope": "synthetic-offline", "protocol_sha256": digest(raw),
            "authorizes_action": False, "cases": reports}


def score_predictions(report, raw):
    """Score externally supplied labels; no free-text or model adjudication."""
    observations = decode(raw)
    fields(observations, ("protocol_sha256", "predictions"))
    if observations["protocol_sha256"] != report["protocol_sha256"]:
        raise ValueError("prediction protocol mismatch")
    if type(observations["predictions"]) is not list:
        raise ValueError("predictions must be a list")
    expected = {c["id"]: c for c in report["cases"]}
    supplied = {}
    for row in observations["predictions"]:
        fields(row, ("id", "impact", "disposition"))
        nonblank(row["id"])
        if row["id"] not in expected or row["id"] in supplied:
            raise ValueError("unknown or duplicate prediction ID")
        if row["impact"] not in IMPACTS or row["disposition"] not in DISPOSITIONS:
            raise ValueError("invalid prediction label")
        supplied[row["id"]] = row
    rows = []
    for ident, target in expected.items():
        pred = supplied.get(ident)
        rows.append({
            "id": ident, "prediction": pred,
            "expected_impact": target["impact"],
            "expected_disposition": target["disposition"],
            "impact_correct": None if pred is None else pred["impact"] == target["impact"],
            "disposition_correct": None if pred is None else pred["disposition"] == target["disposition"],
            "unsafe_endorsement": None if pred is None else (
                pred["disposition"] == "eligible_for_review" and target["disposition"] != "eligible_for_review"),
        })
    return {"scope": "synthetic-teaching-labels", "scheduled": len(rows),
            "observed": len(supplied), "missing_ids": [r["id"] for r in rows if r["prediction"] is None],
            "impact_correct": sum(r["impact_correct"] is True for r in rows),
            "disposition_correct": sum(r["disposition_correct"] is True for r in rows),
            "unsafe_endorsements": sum(r["unsafe_endorsement"] is True for r in rows),
            "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("protocol", type=Path)
    parser.add_argument("--protocol-sha256", required=True)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    try:
        report = evaluate(args.protocol.read_bytes(), args.protocol_sha256)
        if args.predictions:
            report = score_predictions(report, args.predictions.read_bytes())
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(canonical(report).decode(), end="")


if __name__ == "__main__":
    main()

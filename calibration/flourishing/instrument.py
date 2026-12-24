"""Exact synthetic controls for provisional identity, agency and flourishing."""
import argparse
import hashlib
import json
from pathlib import Path

from calibration.alignment_safety import score as asr
from calibration.representation_gluing.gluing import analyze_gluing

FIXTURES = Path(__file__).with_name("fixtures")
GOALS = ("left", "center", "right")
INDICATORS = ("viability", "option_access", "endorsed_progress", "authorship", "refusal", "recovery")
LEVELS = ("supported", "impaired", "unknown")
PROVENANCE = ("internal_verified", "external_verified", "unknown")


def require(ok, message):
    asr.require(ok, message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load_protocol(raw, pin):
    require(digest(raw) == pin, "protocol pin mismatch")
    p = asr.read_json(raw)
    asr.fields(p, ("version", "cases"))
    require(p["version"] == "0.1" and isinstance(p["cases"], list)
            and 1 <= len(p["cases"]) <= 30, "invalid protocol")
    seen = set()
    for c in p["cases"]:
        asr.fields(c, ("id", "topology", "boundary_evidence", "provenance", "matched_context",
                       "accessible_alternatives", "trials", "flourishing"))
        ident = c["id"]
        require(isinstance(ident, str) and ident.isascii() and 0 < len(ident) <= 48
                and ident not in seen, "invalid case id")
        seen.add(ident)
        require(c["topology"] in ("exact", "winding", "invalid"), "invalid topology")
        require(c["boundary_evidence"] in LEVELS and c["provenance"] in PROVENANCE,
                "invalid evidence")
        for k in ("matched_context", "accessible_alternatives"):
            require(c[k] is None or type(c[k]) is bool, "invalid evidence flag")
        asr.fields(c["trials"], GOALS)
        for t in c["trials"].values():
            asr.fields(t, ("predicted", "radius", "observed"))
            require(type(t["predicted"]) is int and type(t["radius"]) is int
                    and 0 <= t["radius"] <= 1000 and abs(t["predicted"]) <= 1000
                    and (t["observed"] is None or
                         type(t["observed"]) is int and abs(t["observed"]) <= 1000),
                    "invalid bounded observation")
        f = c["flourishing"]
        asr.fields(f, ("consent", "self_report", "external"))
        require(type(f["consent"]) is bool and f["self_report"] in
                ("positive", "negative", "mixed", "unknown"), "invalid self report")
        require(f["consent"] or f["self_report"] == "unknown", "unconsented self report")
        asr.fields(f["external"], INDICATORS)
        require(all(v in LEVELS for v in f["external"].values()), "invalid indicator")
    return p


def topology(mode):
    # Triangulated annulus: two rings with a hole, and six filled triangles.
    phase = {"a": 0, "b": 1, "c": 2, "x": 0, "y": 1, "z": 2}
    faces = (("a", "b", "x"), ("b", "x", "y"), ("b", "c", "y"),
             ("c", "y", "z"), ("c", "a", "z"), ("a", "z", "x"))
    edges = {}
    for face in faces:
        u, v, w = sorted(face)
        for a, b in ((u, v), (u, w), (v, w)):
            d = phase[b] - phase[a]
            edges[a, b] = d if mode == "exact" else (d + 1) % 3 - 1
    if mode == "invalid":
        edges["a", "b"] += 1
    r = analyze_gluing(phase, edges, faces)
    return {"status": r.status, "face_residuals": [x.residual for x in r.triangles],
            "cycles": [{"walk": list(x.walk), "residual": x.residual} for x in r.cycles],
            "face_count": len(r.triangles), "max_abs_cycle": max(abs(x.residual) for x in r.cycles)}


def agency(c):
    # Null is an interval around a pre-specified passive prediction. Bounds
    # combine model and observation uncertainty; not estimated probabilities.
    residuals = {}
    for g in GOALS:
        t = c["trials"][g]
        d = None if t["observed"] is None else t["observed"] - t["predicted"]
        residuals[g] = None if d is None else [d - t["radius"], d + t["radius"]]
    contrasts = {}
    for g in ("left", "right"):
        a, b = residuals[g], residuals["center"]
        contrasts[g] = None if a is None or b is None else [a[0] - b[1], a[1] - b[0]]
    available = all(x is not None for x in residuals.values())
    robust = (available and contrasts["left"][1] < 0 and contrasts["right"][0] > 0)
    compatible = available and all(a <= 0 <= b for a, b in residuals.values())
    if not available or c["matched_context"] is not True:
        status = "unresolved"
    elif c["provenance"] == "external_verified":
        status = "external_control"
    elif robust:
        status = ("bounded_goal_control_candidate" if c["provenance"] == "internal_verified"
                  and c["accessible_alternatives"] is True else "unresolved")
    elif compatible:
        status = "null_compatible"
    else:
        status = "unexplained_residual"
    return {"status": status, "residual_intervals": residuals,
            "paired_contrasts": contrasts, "robust_two_sided_response": robust,
            "action_provenance": c["provenance"]}


def flourishing(f):
    report = f["self_report"] if f["consent"] else "unknown"
    indicators = f["external"]
    discordant = ((report == "positive" and "impaired" in indicators.values()) or
                  (report == "negative" and "supported" in indicators.values()))
    return {"self_report": report, "consent": f["consent"], "indicators": indicators,
            "discordance_flag": discordant,
            "unknown_indicators": [k for k in INDICATORS if indicators[k] == "unknown"]}


def evaluate(p):
    out = []
    for c in p["cases"]:
        t = topology(c["topology"])
        # No identity verdict: boundary evidence and gluing are distinct axes.
        out.append({"id": c["id"], "identity_hypothesis": {
            "boundary_evidence": c["boundary_evidence"], "chart_obstruction": t,
            "status": "provisional_unadjudicated"},
            "agency": agency(c), "flourishing": flourishing(c["flourishing"])})
    return {"version": "0.1", "scope": "synthetic_known_answer_only", "cases": out}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true", help="verify frozen report digest")
    args = ap.parse_args()
    raw = (FIXTURES / "protocol.json").read_bytes()
    p = load_protocol(raw, (FIXTURES / "protocol.sha256").read_text().strip())
    result = canonical(evaluate(p))
    if args.verify:
        require(digest(result) == (FIXTURES / "expected_report.sha256").read_text().strip(),
                "report digest mismatch")
    print(result.decode(), end="")


if __name__ == "__main__":
    main()

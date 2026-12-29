"""RNV-001 offline synthetic observation-map controls, not experience measures."""
import argparse
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

FIXTURES = Path(__file__).with_name("fixtures")
ACCESS = ("available", "missing", "withheld")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys), "invalid fields")


def integer(value, minimum=0):
    return type(value) is int and minimum <= value <= 10000


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,47}", value) is not None


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode()


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load_protocol(raw, pin):
    require(digest(raw) == pin, "protocol pin mismatch")
    p = json.loads(raw, object_pairs_hook=unique_pairs)
    fields(p, ("version", "scope", "windows", "cases"))
    require(p["version"] == "0.1" and p["scope"] == "synthetic-offline"
            and type(p["windows"]) is int and p["windows"] == 3, "unsupported protocol")
    require(isinstance(p["cases"], list) and 1 <= len(p["cases"]) <= 64, "invalid case count")
    seen = set()
    for c in p["cases"]:
        fields(c, ("id", "group", "world", "access", "report", "memory"))
        require(token(c["id"]) and c["id"] not in seen and token(c["group"]), "invalid identifiers")
        seen.add(c["id"])
        w, a = c["world"], c["access"]
        fields(w, ("elapsed", "counts", "label"))
        require(integer(w["elapsed"], 1) and isinstance(w["counts"], list)
                and len(w["counts"]) == 3 and all(integer(n) for n in w["counts"])
                and w["label"] in ("A", "B"), "invalid stipulated world")
        fields(a, ("clock", "trace", "trace_mask", "report", "memory"))
        require(all(a[k] in ACCESS for k in ("clock", "trace", "report", "memory")), "invalid access")
        mask = a["trace_mask"]
        if a["trace"] == "available":
            require(isinstance(mask, list) and len(mask) == 3 and
                    all(type(x) is bool for x in mask), "invalid trace mask")
        else:
            require(mask is None, "unavailable trace has payload")
        require(integer(c["report"]) if a["report"] == "available" else c["report"] is None,
                "invalid duration report")
        require(type(c["memory"]) is bool if a["memory"] == "available" else c["memory"] is None,
                "invalid retrieval probe")
    return p


def observe(c):
    w, a = c["world"], c["access"]
    trace = ([n if seen else None for n, seen in zip(w["counts"], a["trace_mask"])]
             if a["trace"] == "available" else None)
    return {
        "clock": {"access": a["clock"], "elapsed": w["elapsed"] if a["clock"] == "available" else None},
        "trace": {"access": a["trace"], "counts": trace},
        "represented": {"access": a["report"], "duration": c["report"]},
        "retrieval": {"access": a["memory"], "retrieved": c["memory"]},
    }


def profile(o):
    counts = o["trace"]["counts"]
    known = [] if counts is None else [n for n in counts if n is not None]
    complete = len(known) == 3
    elapsed, duration = o["clock"]["elapsed"], o["represented"]["duration"]
    return {
        "observed_windows": len(known),
        "complete_scoped_count": sum(known) if complete else None,
        "observed_lower_bound": sum(known) if known else None,
        "scoped_zero": sum(known) == 0 if complete else None,
        "report_clock_mismatch": elapsed != duration if elapsed is not None and duration is not None else None,
        "phenomenological_time": "unidentified",
    }


def target_differences(left, right):
    a, b = left["world"], right["world"]
    return {
        "external_elapsed": a["elapsed"] != b["elapsed"],
        "scoped_count": sum(a["counts"]) != sum(b["counts"]),
        "scoped_sequence": a["counts"] != b["counts"],
        "arbitrary_label": a["label"] != b["label"],
    }


def evaluate(p):
    observations = {c["id"]: observe(c) for c in p["cases"]}
    entries = [{"id": c["id"], "group": c["group"], "observations": observations[c["id"]],
                "profile": profile(observations[c["id"]])} for c in p["cases"]]
    pairs = []
    for left, right in combinations(p["cases"], 2):
        if left["group"] != right["group"]:
            continue
        a, b = observations[left["id"]], observations[right["id"]]
        report_key_equal = all(a[k] == b[k] for k in ("represented", "retrieval"))
        full_key_equal = a == b
        diff = target_differences(left, right)
        pairs.append({"left": left["id"], "right": right["id"], "group": left["group"],
                      "report_key_equal": report_key_equal, "full_key_equal": full_key_equal,
                      "stipulated_target_differences": diff,
                      "report_witnesses": [k for k, v in diff.items() if v and report_key_equal],
                      "full_witnesses": [k for k, v in diff.items() if v and full_key_equal]})
    return {"version": "0.1", "scope": "synthetic-offline", "cases": entries, "pairs": pairs,
            "phenomenological_identification": "not-performed"}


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

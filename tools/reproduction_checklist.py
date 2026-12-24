"""Generate a reviewer checklist from a result and its preregistration."""
import argparse
import json
import re
from pathlib import Path
from stat import S_ISREG

import yaml

from evidence_trail import ROOT, trace_with_records
from validate import load_schemas, load_yaml, record_digest


def _authorization_record(root, rid):
    if not re.fullmatch(r"AUTH-[0-9]{4}", rid):
        raise ValueError(f"invalid authorization ID: {rid!r}")
    directory = root / "authorizations"
    path = directory / f"{rid}.yaml"
    rel = path.relative_to(root).as_posix()
    # A case-insensitive lookup can select the wrong record. Also reject
    # a second .yml copy, which might carry a different status.
    directories = [p.name for p in root.iterdir() if p.name.casefold() == directory.name]
    if directories != [directory.name]:
        raise ValueError(f"{rel}: missing or ambiguous directory")
    names = {path.name.casefold(), f"{rid}.yml".casefold()}
    if [p.name for p in directory.iterdir() if p.name.casefold() in names] != [path.name]:
        raise ValueError(f"{rel}: missing or ambiguous filename")
    if not S_ISREG(path.stat().st_mode):
        raise ValueError(f"{rel}: expected a regular file")

    schema = load_schemas(ROOT).get("authorization")
    if schema is None:
        raise ValueError("missing authorization schema")
    # Malformed explicit YAML tags and deep inputs can raise native
    # Python exceptions before the schema sees a record.
    try:
        record = load_yaml(path)
    except (yaml.YAMLError, ValueError, AttributeError, TypeError, LookupError,
            OverflowError, RecursionError) as exc:
        raise ValueError(f"{rel}: unreadable authorization YAML") from exc
    if not schema.is_valid(record) or record["id"] != rid:
        raise ValueError(f"{rel}: invalid authorization or mismatched ID")
    # A revocation can change status without changing the record digest.
    return {"path": rel, "digest": record_digest(record), "status": record["status"],
            "expires": record.get("expires"), "scope": record["scope"],
            "boundaries": record["boundaries"], "requested_by": record["requested_by"],
            "authorized_by": record.get("authorized_by"), "risk_reviews": record["risk_reviews"]}


def report(record_id, root, *, include_authorization=False):
    trail, linked = trace_with_records(root, record_id)
    if trail["gaps"]:
        raise ValueError("; ".join(trail["gaps"]))
    result = linked["result"]
    plan = linked["prereg"]
    hypothesis = linked["hypothesis"]
    reproduction = result["reproduction"]
    tasks = []
    holds = []

    def task(label, details):
        tasks.append({"done": False, "task": label, "recorded": details})

    if result["status"] == "retracted":
        holds.append("Retracted: inspect the reason before relying on this result.")
    if plan["risk_class"] == "consequential":
        holds.append("Consequential: stop for independent human authorization review.")
    permissions = {k: plan.get(k) for k in ("risk_class", "authorization", "stop_conditions")}
    if include_authorization and "authorization" in plan:
        permissions["preregistration_date"] = plan["provenance"]["date"]
        permissions["authorization_record"] = _authorization_record(root, plan["authorization"])
    task("Review risk and permissions; this report grants none", permissions)
    task("Check the plan and hypothesis against the versions intended for reproduction", {
        "preregistration": {"id": plan["id"], "digest": record_digest(plan)},
        "hypothesis": {
            "id": hypothesis["id"], "digest": record_digest(hypothesis),
            "status": hypothesis["status"], "statement": hypothesis["statement"],
            "falsification_criteria": hypothesis["falsification_criteria"],
        },
    })
    task("Compare design and deviations", {"design": plan["design"],
                                           "deviations": result["deviations_from_prereg"]})
    task("Review environment and command as untrusted text",
         {k: reproduction[k] for k in ("environment", "command")})
    task("Confirm evaluation data identity", plan.get("evaluation_data_sha256"))
    artifacts = reproduction["artifacts"]
    if not artifacts:
        task("Investigate empty artifact manifest", [])
    # Match ARTIFACT on the literal path. Keep every declaration for inspection.
    first_by_path = {}
    flagged = set()
    for index, artifact in enumerate(artifacts):
        path = artifact["path"]
        first = first_by_path.setdefault(path, index)
        if path not in flagged and artifact["sha256"] != artifacts[first]["sha256"]:
            holds.append(f"Conflicting SHA-256 digests for {path!r} in "
                         f"reproduction.artifacts[{first}] and [{index}].")
            flagged.add(path)
        task("Compare locally computed SHA-256 with manifest", artifact)
    task("Compare metrics under the recorded analysis plan",
         {"metrics": plan["metrics"], "analysis": plan["analysis_plan"]})
    task("Record discrepancies, failures and independence limits",
         {"outcome": result["outcome"], "summary": result["summary"]})
    if trail["verifications"]:
        # Point to every direct check without disclosing prior judgments.
        links = [{key: row[key] for key in ("id", "path", "pin_status")}
                 for row in trail["verifications"]]
        task("After recording your findings, compare each verification's scope and outcome",
             {"verifications": links})
    return {"result": trail["result"], "plan": plan["id"], "holds": holds,
            "retraction_reason": result.get("retraction_reason"), "tasks": tasks}


def main():
    from cli_paths import ReportRoot

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-authorization", action="store_true",
                        help="show the linked authorization, dates and recorded risk reviews")
    parser.add_argument("record_id")
    parser.add_argument("--root", action=ReportRoot, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        output = report(args.record_id, args.root, include_authorization=args.include_authorization)
        print(json.dumps(output, indent=2, sort_keys=True))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()

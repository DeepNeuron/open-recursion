"""Generate a reviewer checklist from a result and its preregistration."""
import argparse
import json
from pathlib import Path

import yaml

from validate import load_yaml
from evidence_trail import trace


def report(record_id, root):
    trail = trace(root, record_id)
    if trail["gaps"]:
        raise ValueError("; ".join(trail["gaps"]))
    result = load_yaml(root / trail["result"]["path"])
    plan = load_yaml(root / trail["preregistration"]["path"])
    reproduction = result["reproduction"]
    tasks = []
    holds = []

    def task(label, details):
        tasks.append({"done": False, "task": label, "recorded": details})

    if result["status"] == "retracted":
        holds.append("Retracted: inspect the reason before relying on this result.")
    if plan["risk_class"] == "consequential":
        holds.append("Consequential: stop for independent human authorization review.")
    task("Review risk and permissions; this report grants none",
         {k: plan.get(k) for k in ("risk_class", "authorization", "stop_conditions")})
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
    return {"result": trail["result"], "plan": plan["id"], "holds": holds,
            "retraction_reason": result.get("retraction_reason"), "tasks": tasks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record_id")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        output = report(args.record_id, args.root)
        print(json.dumps(output, indent=2, sort_keys=True))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()

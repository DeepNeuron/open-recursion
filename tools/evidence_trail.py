"""Trace a result's recorded evidence without adjudicating it."""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

from validate import load_schemas, load_yaml, pin_status, record_digest

ROOT = Path(__file__).resolve().parent.parent
NOTICE = ("This report describes records on disk. Pins check the recorded target, "
          "not artifact contents, independence, completeness, or truth.")


def trace(root, result_id):
    return trace_with_records(root, result_id)[0]


def trace_with_records(root, result_id):
    """Keep the validated inputs for the checklist separate from the public report."""
    linked = {}
    report = _trace(root, result_id, linked)
    return report, linked


def _trace(root, result_id, linked):
    schemas = load_schemas(ROOT)
    gaps = []

    def read(directory, kind, rid, pattern):
        if not re.fullmatch(pattern, rid):
            raise ValueError(f"invalid {kind} ID: {rid!r}")
        rel = Path(directory) / f"{rid}.yaml"
        path = root / rel
        try:
            data = load_yaml(path)
        except FileNotFoundError:
            gaps.append(f"Missing {rel.as_posix()}")
            return None
        except (ValueError, yaml.YAMLError):
            gaps.append(f"Unreadable YAML: {rel.as_posix()}")
            return None
        valid = (isinstance(data, dict) and schemas.first_error(kind, data) is None
                 and data.get("id") == rid)
        if valid and kind == "prereg":
            from validate import check_prereg_links

            check_prereg_links(data, rel)
        if not valid:
            gaps.append(f"Invalid record: {rel.as_posix()}")
            return None
        if kind != "verification":
            linked[kind] = data
        return data

    def reference(directory, rid, data):
        return {"id": rid, "path": f"{directory}/{rid}.yaml", "available": data is not None}

    result = read("results", "result", result_id, r"RES-[0-9]{4}")
    if result is not None:
        from validate import check_result_strings

        check_result_strings(result, f"results/{result_id}.yaml", "prereg", "status", "outcome")
    report = {"notice": NOTICE, "result": reference("results", result_id, result),
              "preregistration": None, "hypothesis": None, "verifications": [],
              "mixed_recorded_outcomes": False, "gaps": gaps}
    if result is None:
        return report

    digest = record_digest(result)
    report["result"].update(status=result["status"], outcome=result["outcome"], digest=digest)
    pre_id = result["prereg"]
    pre = read("prereg", "prereg", pre_id, r"PRE-[0-9]{4}")
    report["preregistration"] = reference("prereg", pre_id, pre)
    if pre is not None:
        hyp_id = pre["hypothesis"]
        hyp = read("hypotheses", "hypothesis", hyp_id, r"H-[0-9]{4}")
        report["hypothesis"] = reference("hypotheses", hyp_id, hyp)

    for path in sorted((root / "verifications").glob("*.yaml")):
        if not re.fullmatch(r"VER-[0-9]{4}", path.stem):
            gaps.append(f"Invalid verification filename: verifications/{path.name}")
            continue
        verification = read("verifications", "verification", path.stem, r"VER-[0-9]{4}")
        if verification is None or verification["target"] != result_id:
            continue
        pin = verification.get("target_sha256")
        report["verifications"].append({
            **reference("verifications", path.stem, verification),
            "verifier": verification["verifier"],
            "method": verification["method"],
            "declared_independence": verification["independence"]["class"],
            "outcome": verification["outcome"],
            "checked": verification["checked"],
            "target_sha256": pin,
            "pin_status": pin_status("result", result, pin, digest=digest),
        })

    outcomes = {row["outcome"] for row in report["verifications"]}
    report["mixed_recorded_outcomes"] = {"confirms", "disputes"} <= outcomes
    return report


def markdown(report):
    result = report["result"]
    lines = [f"# Evidence trail: {result['id']}", "", report["notice"], "",
             f"- Result: [{result['id']}]({result['path']})"]
    if result["available"]:
        lines[-1] += f" — {result['status']}, {result['outcome']}"
    for label, key in (("Preregistration", "preregistration"), ("Hypothesis", "hypothesis")):
        row = report[key]
        if row:
            lines.append(f"- {label}: [{row['id']}]({row['path']})"
                         + ("" if row["available"] else " (unavailable)"))
    lines.extend(["", "## Direct verifications", ""])
    for row in report["verifications"]:
        checked = ", ".join(row["checked"])
        lines.append(f"- [{row['id']}]({row['path']}) — {row['method']}, {row['outcome']}; "
                     f"checked: {checked}; declared independence: {row['declared_independence']}; pin: {row['pin_status']}")
    if not report["verifications"]:
        lines.append("No readable direct verifications found.")
    if any(row["pin_status"] == "historical" for row in report["verifications"]):
        lines.extend(["", "Historical pins match the result without the retraction reason. "
                      "They carry no credit for the current record."])
    if report["mixed_recorded_outcomes"]:
        lines.append("Recorded outcomes include both confirms and disputes; inspect checked aspects, methods, and pins.")
    if report["gaps"]:
        lines.extend(["", "## Gaps", "", *(f"- {gap}" for gap in report["gaps"])])
    return "\n".join(lines)


def main(argv=None):
    from cli_paths import ReportRoot

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_id")
    parser.add_argument("--root", action=ReportRoot, default=ROOT, help="record tree (default: this checkout)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args(argv)
    try:
        report = trace(args.root, args.result_id)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"evidence trail: {exc}\n")
    print(json.dumps(report, indent=2) if args.format == "json" else markdown(report))
    return 0 if report["result"]["available"] else 1


if __name__ == "__main__":
    sys.exit(main())

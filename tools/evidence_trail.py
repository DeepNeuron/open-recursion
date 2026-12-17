"""Trace a result's recorded evidence without adjudicating it."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

from validate import load_schemas, load_yaml, record_digest

ROOT = Path(__file__).resolve().parent.parent
NOTICE = ("This report describes records on disk. Pins check the recorded target, "
          "not artifact contents, independence, completeness, or truth.")


def trace(root, result_id):
    schemas = load_schemas(ROOT)
    gaps = []

    def read(directory, kind, rid, pattern):
        if not re.fullmatch(pattern, rid):
            raise ValueError(f"invalid {kind} ID: {rid!r}")
        rel = Path(directory) / f"{rid}.yaml"
        path = root / rel
        try:
            # Opening a path can accept the wrong case. Verification names
            # already come from the directory listing below.
            if kind != "verification" and not any(p.name == path.name for p in path.parent.iterdir()):
                raise FileNotFoundError(path)
            data = load_yaml(path)
        except FileNotFoundError:
            gaps.append(f"Missing {rel.as_posix()}")
            return None
        except (ValueError, yaml.YAMLError):
            gaps.append(f"Unreadable YAML: {rel.as_posix()}")
            return None
        if not isinstance(data, dict) or data.get("id") != rid or not schemas[kind].is_valid(data):
            gaps.append(f"Invalid record: {rel.as_posix()}")
            return None
        return data

    def reference(directory, rid, data):
        return {"id": rid, "path": f"{directory}/{rid}.yaml", "available": data is not None}

    result = read("results", "result", result_id, r"RES-[0-9]{4}")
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

    # glob can silently suppress directory read errors, hiding reviews.
    directory = root / "verifications"
    try:
        paths = sorted(directory.iterdir())
    except FileNotFoundError:
        if directory.is_symlink():
            raise  # A broken link is a failed scan, not an omitted directory.
        gaps.append("Missing verifications/")
        return report

    for path in paths:
        if path.name == "README.md":
            continue
        if not re.fullmatch(r"VER-[0-9]{4}\.yaml", path.name):
            # Keep unexpected names on one line and literal in Markdown.
            name = quote(path.name, errors="surrogateescape")
            gaps.append(f"Invalid verification filename: verifications/{name}")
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
            "pin_status": "unpinned" if pin is None else "matches" if pin == digest else "stale",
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
    if report["mixed_recorded_outcomes"]:
        lines.append("Recorded outcomes include both confirms and disputes; inspect checked aspects, methods, and pins.")
    if report["gaps"]:
        lines.extend(["", "## Gaps", "", *(f"- {gap}" for gap in report["gaps"])])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_id")
    parser.add_argument("--root", type=Path, default=ROOT, help="record tree (default: this checkout)")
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

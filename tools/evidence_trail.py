"""Trace a result's recorded evidence without adjudicating it."""
import argparse
import json
import re
import sys
from os.path import samestat
from pathlib import Path
from stat import S_ISREG
from urllib.parse import quote

import yaml

from validate import load_schemas, load_yaml, pin_status, record_digest

ROOT = Path(__file__).resolve().parent.parent
NOTICE = ("This report describes records on disk. Pins check the recorded target, "
          "not artifact contents, independence, completeness, or truth.")


def trace(root, result_id):
    schemas = load_schemas(ROOT)
    gaps = []
    # A checkout can contain both verifications/ and Verifications/. Never
    # combine them or let a case-insensitive lookup choose which to read.
    try:
        root_names = {path.name for path in root.iterdir()}
    except FileNotFoundError:
        root_names = set()
    for name in sorted(root_names):
        expected = name.casefold()
        if name != expected and expected in {"results", "prereg", "hypotheses", "verifications"}:
            gaps.append(f"Skipped {name} (expected {expected}/)")

    def read(directory, kind, rid, pattern):
        if not re.fullmatch(pattern, rid):
            raise ValueError(f"invalid {kind} ID: {rid!r}")
        rel = Path(directory) / f"{rid}.yaml"
        path = root / rel
        try:
            # Opening a path can accept the wrong case. Verification names
            # already come from the directory listing below.
            if directory not in root_names:
                raise FileNotFoundError(path)
            if kind != "verification":
                # Look for case variants and .yml copies of this ID, even
                # when the exact .yaml name comes first in the listing.
                spellings = {path.name.casefold(), f"{rid}.yml".casefold()}
                names = sorted(p.name for p in path.parent.iterdir() if p.name.casefold() in spellings)
                for name in names:
                    if name != path.name:
                        gaps.append(f"Skipped {directory}/{name} (expected {path.name})")
                if path.name not in names:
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
    if "verifications" not in root_names:
        gaps.append("Missing verifications/")
        return report

    directory = root / "verifications"
    before = directory.stat()
    for path in sorted(directory.iterdir()):
        if path.name == "README.md":
            if not S_ISREG(path.stat().st_mode):
                gaps.append("Expected a regular file: verifications/README.md")
            continue
        if not re.fullmatch(r"VER-[0-9]{4}\.yaml", path.name):
            # Keep unexpected names on one line and literal in Markdown.
            name = quote(path.name, errors="surrogateescape")
            gaps.append(f"Invalid verification filename: verifications/{name}")
            continue
        verification = read("verifications", "verification", path.stem, r"VER-[0-9]{4}")
        if verification is None:
            continue
        target = verification["target"]
        if target != result_id:
            # A YAML block can retain a final newline. Flag the near match
            # without attributing the review or its pin to this result.
            if target.strip() == result_id:
                gaps.append(f"Skipped verifications/{path.name} (whitespace around target {result_id})")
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

    # Paths from the listing can point into a different directory by the
    # time a review is read. A new review can also miss the listing.
    after = directory.stat()
    if not samestat(before, after) or before.st_mtime_ns != after.st_mtime_ns:
        raise OSError(f"{directory} changed during the verification scan")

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

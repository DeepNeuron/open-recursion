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

from validate import (
    SchemaInputError, TargetPins, check_prereg_links, check_result_strings,
    load_schemas, load_yaml, record_digest,
)

ROOT = Path(__file__).resolve().parent.parent
NOTICE = ("This report describes records on disk. Pins check the recorded target, "
          "not artifact contents, independence, completeness, or truth.")


def reference(directory, rid, data):
    row = {"id": rid, "path": f"{directory}/{rid}.yaml", "available": data is not None}
    if data is not None and directory in ("prereg", "hypotheses"):
        # A verification of the result pins neither of these linked records.
        field = "risk_class" if directory == "prereg" else "status"
        row[field] = data[field]
        row["digest"] = record_digest(data)
    return row


def _check_text_fields(data, location, *required, optional=()):
    """Check only the fields the trail uses, after the snapshot schema accepts a record."""
    if not isinstance(data, dict):
        raise SchemaInputError(f"{location}: expected a mapping")
    for key in (*required, *optional):
        if key in optional and key not in data:
            continue
        if not isinstance(data.get(key), str):
            raise SchemaInputError(f"{location}.{key}: expected a string")


def _check_text_list(items, location, *, nonempty=False):
    if not isinstance(items, list) or (nonempty and not items):
        expected = "a nonempty list" if nonempty else "a list"
        raise SchemaInputError(f"{location}: expected {expected}")
    for index, item in enumerate(items):
        if not isinstance(item, str):
            raise SchemaInputError(f"{location}[{index}]: expected a string")


def _check_verification(record, path, *, include_model_versions):
    _check_text_fields(record, path, "verifier", "method", "outcome",
                       optional=("target_sha256", "findings", "not_checked"))
    _check_text_list(record.get("checked"), f"{path}.checked", nonempty=True)
    _check_text_fields(record.get("evidence"), f"{path}.evidence",
                       optional=("log_sha256", "ci_run", "notes"))

    provenance = record.get("provenance")
    optional = ("requested_by", "model_version") if include_model_versions else ("requested_by",)
    _check_text_fields(provenance, f"{path}.provenance", "author", "date", "limitation_origin",
                       optional=optional)
    if "drafted_with" in provenance:
        _check_text_list(provenance["drafted_with"], f"{path}.provenance.drafted_with")

    independence = record.get("independence")
    _check_text_fields(independence, f"{path}.independence", "class", "justification")
    if "lineage" in independence:
        _check_text_fields(independence["lineage"], f"{path}.independence.lineage",
                           "relationship", optional=("direction", "source", "notes"))
    if "procedure" in independence:
        _check_text_fields(independence["procedure"], f"{path}.independence.procedure",
                           "method", "inputs", "prior_outputs", optional=("notes",))


def _verification_row(verification, state):
    independence = verification["independence"]
    provenance = verification["provenance"]
    return {
        **reference("verifications", verification["id"], verification),
        "verifier": verification["verifier"],
        "record_author": provenance["author"],
        "record_date": provenance["date"],
        "limitation_origin": provenance["limitation_origin"],
        **{key: provenance[key] for key in ("requested_by", "drafted_with") if key in provenance},
        "method": verification["method"],
        "declared_independence": independence["class"],
        "independence_justification": independence["justification"],
        **{key: independence[key] for key in ("lineage", "procedure") if key in independence},
        "outcome": verification["outcome"],
        "checked": verification["checked"],
        "evidence": verification["evidence"],
        **{key: verification[key] for key in ("findings", "not_checked") if key in verification},
        "target_sha256": verification.get("target_sha256"),
        "pin_status": state,
    }


def trace(root, result_id, *, include_model_versions=False):
    return _trace(root, result_id, {}, include_model_versions=include_model_versions)


def trace_with_records(root, result_id, *, include_verifications=False):
    """Keep the validated inputs for the checklist separate from the public report."""
    linked = {"verifications": {}} if include_verifications else {}
    report = _trace(root, result_id, linked)
    return report, linked


def _trace(root, result_id, linked, *, include_model_versions=False):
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
        valid = (isinstance(data, dict) and schemas.first_error(kind, data) is None
                 and data.get("id") == rid)
        if not valid:
            gaps.append(f"Invalid record: {rel.as_posix()}")
            return None
        if kind == "result":
            check_result_strings(data, rel, "prereg", "status", "outcome")
            _check_text_list(data.get("deviations_from_prereg"), f"{rel}: deviations_from_prereg")
            if data["status"] == "retracted":
                check_result_strings(data, rel, "retraction_reason")
                if not data["retraction_reason"].strip():
                    raise SchemaInputError(f"{rel}: expected a nonblank retraction_reason")
        elif kind == "prereg":
            check_prereg_links(data, rel)
        elif kind == "hypothesis":
            _check_text_fields(data, f"{rel}: hypothesis", "status")
        elif kind == "verification":
            # Only the target is needed to decide whether this record belongs in the trail.
            _check_text_fields(data, f"{rel}: verification", "target")
            return data
        if include_model_versions:
            _check_text_fields(data.get("provenance"), f"{rel}: provenance",
                               optional=("model_version",))
        linked[kind] = data
        return data

    def add_version(row, data):
        if include_model_versions and data is not None and "model_version" in data["provenance"]:
            row["record_model_version"] = data["provenance"]["model_version"]

    result = read("results", "result", result_id, r"RES-[0-9]{4}")
    report = {"notice": NOTICE, "result": reference("results", result_id, result),
              "preregistration": None, "hypothesis": None, "verifications": [],
              "mixed_recorded_outcomes": False, "gaps": gaps}
    pre = None
    if result is not None:
        digest = record_digest(result)
        pins = TargetPins("result", result, digest)
        report["result"].update(status=result["status"], outcome=result["outcome"], digest=digest)
        report["result"]["deviations_from_prereg"] = result["deviations_from_prereg"]
        add_version(report["result"], result)
        if result["status"] == "retracted":
            report["result"]["retraction_reason"] = result["retraction_reason"]
        pre_id = result["prereg"]
        pre = read("prereg", "prereg", pre_id, r"PRE-[0-9]{4}")
        report["preregistration"] = reference("prereg", pre_id, pre)
    if pre is not None:
        add_version(report["preregistration"], pre)
        hyp_id = pre["hypothesis"]
        hyp = read("hypotheses", "hypothesis", hyp_id, r"H-[0-9]{4}")
        report["hypothesis"] = reference("hypotheses", hyp_id, hyp)
        add_version(report["hypothesis"], hyp)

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
        _check_verification(verification, f"verifications/{path.name}: verification",
                            include_model_versions=include_model_versions)
        pin = verification.get("target_sha256")
        # A verification names its target even in a partial checkout.
        if result is None:
            state = "unpinned" if pin is None else "target-unavailable"
        else:
            state = pins.status(pin)
        row = _verification_row(verification, state)
        add_version(row, verification)
        report["verifications"].append(row)
        if "verifications" in linked:
            linked["verifications"][path.stem] = verification

    # Paths from the listing can point into a different directory by the
    # time a review is read. A new review can also miss the listing.
    after = directory.stat()
    if not samestat(before, after) or before.st_mtime_ns != after.st_mtime_ns:
        raise OSError(f"{directory} changed during the verification scan")

    outcomes = {row["outcome"] for row in report["verifications"]}
    report["mixed_recorded_outcomes"] = {"confirms", "disputes"} <= outcomes
    return report


def _can_display(text, encoding):
    if not encoding:
        return True
    # Some codecs accept a character but decode it as another one.
    try:
        return text.encode(encoding).decode(encoding) == text
    except UnicodeError:
        return False


def markdown(report, *, encoding=None):
    dash = "—" if _can_display("—", encoding) else "--"

    def declaration(note):
        """Quote a declaration as one literal Markdown list item."""
        text = " ".join(note.split())
        if not text:
            return "_Blank entry_"
        prefix = ""
        if not _can_display(text, encoding):
            prefix, text = "*Escaped* ", ascii(text)
        elif not text.isprintable():
            text = repr(text)
        # A longer delimiter keeps backticks in the note inside the code span.
        ticks = "`" * (1 + max(map(len, re.findall("`+", text)), default=0))
        return f"{prefix}{ticks} {text} {ticks}"

    def model_version(row, label, indent=""):
        if "record_model_version" in row:
            text = declaration(row["record_model_version"])
            lines.append(f"{indent}- **{label} model version** {dash} {text}")

    result = report["result"]
    lines = [f"# Evidence trail: {result['id']}", "", report["notice"], "",
             f"- Result: [{result['id']}]({result['path']})"]
    if result["available"]:
        lines[-1] += f" {dash} {result['status']}, {result['outcome']}"
        lines.append(f"- **Result SHA-256** {dash} {declaration(result['digest'])}")
        model_version(result, "Result")
        if "retraction_reason" in result:
            lines.append(f"- **Retraction reason** {dash} {declaration(result['retraction_reason'])}")
    else:
        lines[-1] += " (unavailable)"
    for label, key in (("Preregistration", "preregistration"), ("Hypothesis", "hypothesis")):
        row = report[key]
        if row:
            lines.append(f"- {label}: [{row['id']}]({row['path']})"
                         + ("" if row["available"] else " (unavailable)"))
            if row["available"]:
                if key == "preregistration":
                    lines[-1] += f" {dash} declared risk: {row['risk_class']}"
                else:
                    lines[-1] += f" {dash} status: {row['status']}"
                lines.append(f"- **{label} SHA-256** {dash} {declaration(row['digest'])}")
                model_version(row, label)
    if result["available"]:
        notes = result["deviations_from_prereg"]
        lines.extend(["", "## Declared deviations from the plan", ""])
        if notes:
            lines.extend(f"- {declaration(note)}" for note in notes)
        else:
            lines.append("No deviations declared.")
    lines.extend(["", "## Direct verifications", ""])
    for row in report["verifications"]:
        checked = ", ".join(row["checked"])
        lines.append(f"- [{row['id']}]({row['path']}) {dash} {row['method']}, {row['outcome']}; "
                     f"checked: {checked}; verifier: {declaration(row['verifier'])}; "
                     f"declared independence: {row['declared_independence']}; pin: {row['pin_status']}")
        for key, label in (("record_author", "Record author"),
                           ("record_date", "Record date"),
                           ("limitation_origin", "Limitation origin")):
            lines.append(f"  - **{label}** {dash} {declaration(row[key])}")
        model_version(row, "Record", "  ")
        if "requested_by" in row:
            lines.append(f"  - **Requested by** {dash} {declaration(row['requested_by'])}")
        if "drafted_with" in row:
            names = row["drafted_with"]
            value = declaration(", ".join(names)) if names else "_Empty list_"
            lines.append(f"  - **Drafted with** {dash} {value}")
        if row["target_sha256"] is not None:
            lines.append(f"  - **Target SHA-256** {dash} {declaration(row['target_sha256'])}")
        lineage = row.get("lineage", {})
        procedure = row.get("procedure", {})
        evidence = row["evidence"]
        for source, key, label in (
            (row, "independence_justification", "Independence justification"),
            (lineage, "relationship", "Model lineage"),
            (lineage, "direction", "Lineage direction"),
            (lineage, "source", "Lineage source"),
            (lineage, "notes", "Lineage notes"),
            (procedure, "method", "Method overlap"),
            (procedure, "inputs", "Input overlap"),
            (procedure, "prior_outputs", "Prior outputs"),
            (procedure, "notes", "Procedure notes"),
            (evidence, "log_sha256", "Log SHA-256"),
            (evidence, "ci_run", "CI run"),
            (evidence, "notes", "Evidence notes"),
            (row, "findings", "Findings"),
            (row, "not_checked", "Not checked"),
        ):
            if key in source:
                lines.append(f"  - **{label}** {dash} {declaration(source[key])}")
    if not report["verifications"]:
        lines.append("No readable direct verifications found.")
    if any(row["pin_status"] == "historical" for row in report["verifications"]):
        lines.extend(["", "Historical pins match the result without the retraction reason. "
                      "They carry no credit for the current record."])
    if report["mixed_recorded_outcomes"]:
        lines.extend(["", "Recorded outcomes include both confirms and disputes; "
                      "inspect checked aspects, methods, and pins."])
    if report["gaps"]:
        lines.extend(["", "## Gaps", ""])
        for gap in report["gaps"]:
            lines.append("- " + (gap if _can_display(gap, encoding) else declaration(gap)))
    return "\n".join(lines)


def main(argv=None):
    from cli_paths import ReportRoot

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result_id")
    parser.add_argument("--root", action=ReportRoot, default=ROOT, help="record tree (default: this checkout)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--include-model-versions", action="store_true",
                        help="include each record's self-reported provenance.model_version when present")
    args = parser.parse_args(argv)
    try:
        report = trace(args.root, args.result_id, include_model_versions=args.include_model_versions)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"evidence trail: {exc}\n")
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(markdown(report, encoding=getattr(sys.stdout, "encoding", None)))
    return 0 if report["result"]["available"] else 1


if __name__ == "__main__":
    sys.exit(main())

"""Count opportunities for the ARTIFACT rule to compare recorded digests."""
import argparse
from collections import Counter
import json
from pathlib import Path
from stat import S_ISREG

import yaml

from validate import check_artifact_manifest, check_result_strings, load_schemas, load_yaml


def _pair_count(counts):
    # Each group of n equal keys contributes n choose 2 unordered pairs.
    return sum(n * (n - 1) // 2 for n in counts.values())


def _digest_counts(artifacts, paths):
    """Count matching pairs and entries that differ from the first digest per path."""
    digests = Counter()
    first = {}
    conflicts = 0
    for item in artifacts:
        path = item["path"]
        if paths[path] == 1:
            continue
        digest = item["sha256"]
        digests[path, digest] += 1
        if first.setdefault(path, digest) != digest:
            conflicts += 1
    return _pair_count(digests), conflicts


def artifact_exposure(root):
    # A case-insensitive lookup alone can read a different snapshot on disk.
    names = sorted(p.name for p in root.iterdir() if p.name.casefold() == "results")
    if "results" not in names:
        raise ValueError(f"missing {root / 'results'}")
    if len(names) > 1:
        raise ValueError(f"ambiguous results directory in {root}: {', '.join(names)}")

    schemas = load_schemas(root)
    if "result" not in schemas:
        raise ValueError(f"missing {root / 'schemas/result.schema.yaml'}")

    files = []
    unexpected = []
    for path in sorted((root / "results").iterdir(), key=lambda p: p.name):
        if path.suffix == ".yaml":
            files.append(path)
        elif path.name != "README.md" or not S_ISREG(path.stat().st_mode):
            unexpected.append(path.name)

    excluded = {}
    entries = 0
    repeated_path_results = 0
    entries_after_first = 0
    entries_conflicting_with_first = 0
    same_path_pairs = 0
    matching_digest_pairs = 0
    results_with_digest_conflicts = 0

    for path in files:
        try:
            result = load_yaml(path)
        except (ValueError, yaml.YAMLError):
            excluded[path.name] = "unreadable YAML"
            continue
        if schemas.first_error("result", result) is not None:
            excluded[path.name] = "fails result schema"
            continue
        check_result_strings(result, path, "id")
        if result["id"] != path.stem:
            excluded[path.name] = "ID differs from filename"
            continue

        check_artifact_manifest(result, path)
        artifacts = result["reproduction"]["artifacts"]
        entries += len(artifacts)
        paths = Counter(item["path"] for item in artifacts)
        # Each distinct path starts its own group within this result.
        entries_after_first += len(artifacts) - len(paths)
        pairs = _pair_count(paths)
        same_path_pairs += pairs
        if pairs:
            repeated_path_results += 1
            matching, conflicts = _digest_counts(artifacts, paths)
            entries_conflicting_with_first += conflicts
            matching_digest_pairs += matching
            if matching < pairs:
                results_with_digest_conflicts += 1

    report = {
        "result_files": len(files),
        "eligible_results": len(files) - len(excluded),
        "artifact_entries": entries,
        "results_with_repeated_paths": repeated_path_results,
        "entries_after_first_for_path": entries_after_first,
        "entries_conflicting_with_first": entries_conflicting_with_first,
        "same_path_pairs": same_path_pairs,
        "matching_digest_pairs": matching_digest_pairs,
        "conflicting_digest_pairs": same_path_pairs - matching_digest_pairs,
        "results_with_digest_conflicts": results_with_digest_conflicts,
        "excluded": excluded,
    }
    if unexpected:
        report["unexpected_entries"] = unexpected
    return report


def main():
    from cli_paths import ReportRoot

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action=ReportRoot, default=Path(__file__).resolve().parents[1],
                        help="checkout containing results/ and schemas/")
    args = parser.parse_args()
    try:
        report = artifact_exposure(args.root)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

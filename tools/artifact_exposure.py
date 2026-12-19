"""Count opportunities for the ARTIFACT rule to compare recorded digests."""
import argparse
from collections import Counter
import json
from pathlib import Path

import yaml
from jsonschema.exceptions import SchemaError

from validate import load_schemas, load_yaml


def _pair_count(counts):
    # Each group of n equal keys contributes n choose 2 unordered pairs.
    return sum(n * (n - 1) // 2 for n in counts.values())


def artifact_exposure(root):
    schema = load_schemas(root).get("result")
    if schema is None:
        raise ValueError(f"missing result schema in {root / 'schemas'}")
    files = sorted(p for p in (root / "results").iterdir() if p.suffix == ".yaml")
    excluded = {}
    entries = 0
    repeated_path_results = 0
    entries_after_first = 0
    same_path_pairs = 0
    matching_digest_pairs = 0
    results_with_digest_conflicts = 0

    for path in files:
        try:
            result = load_yaml(path)
        except (ValueError, yaml.YAMLError):
            excluded[path.name] = "unreadable YAML"
            continue
        if not schema.is_valid(result):
            excluded[path.name] = "fails result schema"
            continue
        if result["id"] != path.stem:
            excluded[path.name] = "ID differs from filename"
            continue

        artifacts = result["reproduction"]["artifacts"]
        entries += len(artifacts)
        paths = Counter(item["path"] for item in artifacts)
        # Each distinct path starts its own group within this result.
        entries_after_first += len(artifacts) - len(paths)
        pairs = _pair_count(paths)
        same_path_pairs += pairs
        if pairs:
            repeated_path_results += 1
            matching = _pair_count(Counter((item["path"], item["sha256"]) for item in artifacts))
            matching_digest_pairs += matching
            if matching < pairs:
                results_with_digest_conflicts += 1

    return {
        "result_files": len(files),
        "eligible_results": len(files) - len(excluded),
        "artifact_entries": entries,
        "results_with_repeated_paths": repeated_path_results,
        "entries_after_first_for_path": entries_after_first,
        "same_path_pairs": same_path_pairs,
        "matching_digest_pairs": matching_digest_pairs,
        "conflicting_digest_pairs": same_path_pairs - matching_digest_pairs,
        "results_with_digest_conflicts": results_with_digest_conflicts,
        "excluded": excluded,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="checkout containing results/ and schemas/")
    args = parser.parse_args()
    try:
        report = artifact_exposure(args.root)
    except (OSError, ValueError, yaml.YAMLError, SchemaError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

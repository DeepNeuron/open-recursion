"""Count opportunities for the ARTIFACT rule to compare recorded digests."""
import argparse
from collections import Counter
import json
from pathlib import Path

import yaml

from validate import load_schemas, load_yaml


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
        elif path.name != "README.md":
            unexpected.append(path.name)

    excluded = {}
    entries = 0
    repeated_path_results = 0
    same_path_pairs = 0

    for path in files:
        try:
            result = load_yaml(path)
        except (ValueError, yaml.YAMLError):
            excluded[path.name] = "unreadable YAML"
            continue
        if schemas.first_error("result", result) is not None:
            excluded[path.name] = "fails result schema"
            continue
        # A snapshot's schema can accept records that this inventory
        # cannot interpret. Check the fields we use before counting.
        if not isinstance(result, dict) or not isinstance(result.get("id"), str):
            raise ValueError(f"{path}: expected a string result id")
        if result["id"] != path.stem:
            excluded[path.name] = "ID differs from filename"
            continue

        reproduction = result.get("reproduction")
        artifacts = reproduction.get("artifacts") if isinstance(reproduction, dict) else None
        if not isinstance(artifacts, list):
            raise ValueError(f"{path}: expected a list at reproduction.artifacts")
        for index, item in enumerate(artifacts):
            if (not isinstance(item, dict) or not isinstance(item.get("path"), str)
                    or not isinstance(item.get("sha256"), str)):
                raise ValueError(f"{path}: expected string path and sha256 fields "
                                 f"at reproduction.artifacts[{index}]")

        entries += len(artifacts)
        paths = Counter(item["path"] for item in artifacts)
        # Each group of n equal paths contributes n choose 2 unordered pairs.
        pairs = sum(n * (n - 1) // 2 for n in paths.values())
        same_path_pairs += pairs
        if pairs:
            repeated_path_results += 1

    report = {
        "result_files": len(files),
        "eligible_results": len(files) - len(excluded),
        "artifact_entries": entries,
        "results_with_repeated_paths": repeated_path_results,
        "same_path_pairs": same_path_pairs,
        "excluded": excluded,
    }
    if unexpected:
        report["unexpected_entries"] = unexpected
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="checkout containing results/ and schemas/")
    args = parser.parse_args()
    try:
        report = artifact_exposure(args.root)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

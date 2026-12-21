"""Report potential record ID collisions across local Git refs."""
import argparse
from collections import defaultdict
from pathlib import PurePosixPath

from validate import RECORD_DIRS, git_output, resolve_commit, unique_merge_base


def is_record(path):
    return path.parent.as_posix() in RECORD_DIRS and path.suffix == ".yaml"


def records(commit):
    """Map governed filenames to blob IDs without checking out a proposal."""
    tree = git_output("ls-tree", "--full-tree", "-r", "-z", commit, "--", *RECORD_DIRS)
    files = {}
    for entry in tree.split("\0"):
        if not entry:
            continue
        metadata, name = entry.split("\t", 1)
        path = PurePosixPath(name)
        if is_record(path):
            files[path] = metadata.split()[2]
    return files


def added_records(ancestor, tip):
    """Read only new paths, including the destination of a rename."""
    # Root the comparison even when called from a subdirectory. A rename
    # claims its new filename regardless of the old file's contents.
    paths = [f":(top,literal){directory}" for directory in RECORD_DIRS]
    changes = git_output("diff-tree", "-r", "-z", "--raw", "--no-commit-id",
                         "--no-relative", "--no-renames", "--no-abbrev", "--ignore-submodules=none",
                         "--diff-filter=A", ancestor, tip, "--", *paths)
    # Raw -z additions alternate metadata and a literal pathname.
    fields = iter(changes.split("\0"))
    while header := next(fields):
        _, _, _, blob, _ = header.split()
        path = PurePosixPath(next(fields))
        if is_record(path):
            yield path, blob


def collisions(base, refs):
    base_commit = resolve_commit(base)
    claims = defaultdict(dict)
    for ref in dict.fromkeys(refs):
        tip = resolve_commit(ref)
        ancestor = unique_merge_base(base_commit, tip)
        for path, blob in added_records(ancestor, tip):
            claims[path.stem].setdefault((path, blob), []).append(ref)

    # An ID may have landed on the base since a proposal branched off.
    for path, blob in records(base_commit).items():
        if path.stem in claims:
            claims[path.stem].setdefault((path, blob), []).append(base)

    return {rid: versions for rid, versions in claims.items() if len(versions) > 1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", action="append", help="target ref (default: origin/main)")
    parser.add_argument("refs", nargs="+", help="proposal branches, fetched PR refs or commit IDs")
    args = parser.parse_args()
    if args.base and len(set(args.base)) > 1:
        parser.error("conflicting --base values")
    try:
        conflicts = collisions(args.base[0] if args.base else "origin/main", args.refs)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: could not compare proposals: {exc}\n")

    print(f"Potential record ID collisions: {len(conflicts)} (advisory)")
    for rid, versions in sorted(conflicts.items()):
        print(rid)
        for (path, blob), refs in sorted(versions.items()):
            print(f"  {path} ({blob[:12]})  {', '.join(sorted(refs))}")


if __name__ == "__main__":
    main()

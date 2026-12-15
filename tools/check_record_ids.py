"""Report potential record ID collisions across local Git refs."""
import argparse
from collections import defaultdict
from pathlib import PurePosixPath
import subprocess

from validate import RECORD_DIRS


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True)
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip()
        raise ValueError(f"git {' '.join(args)}: {detail or 'comparison failed'}")
    return result.stdout.decode(errors="surrogateescape")


def resolve(ref):
    return git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").strip()


def records(commit):
    """Map governed filenames to blob IDs without checking out a proposal."""
    tree = git("ls-tree", "--full-tree", "-r", "-z", commit, "--", *RECORD_DIRS)
    files = {}
    for entry in tree.split("\0"):
        if not entry:
            continue
        metadata, name = entry.split("\t", 1)
        path = PurePosixPath(name)
        if path.parent.as_posix() in RECORD_DIRS and path.suffix == ".yaml":
            files[path] = metadata.split()[2]
    return files


def collisions(base, refs):
    base_commit = resolve(base)
    claims = defaultdict(dict)
    for ref in dict.fromkeys(refs):
        tip = resolve(ref)
        ancestors = git("merge-base", "--all", base_commit, tip).splitlines()
        if len(ancestors) != 1:
            raise ValueError(f"{base} and {ref} have multiple merge bases")
        previous = records(ancestors[0])
        for path, blob in records(tip).items():
            if path not in previous:
                claims[path.stem].setdefault((path, blob), []).append(ref)

    # An ID may have landed on the base since a proposal branched off.
    for path, blob in records(base_commit).items():
        if path.stem in claims:
            claims[path.stem].setdefault((path, blob), []).append(base)

    return {rid: versions for rid, versions in claims.items() if len(versions) > 1}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="origin/main", help="target ref (default: origin/main)")
    parser.add_argument("refs", nargs="+", help="proposal branches, fetched PR refs or commit IDs")
    args = parser.parse_args()
    try:
        conflicts = collisions(args.base, args.refs)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: could not compare proposals: {exc}\n")

    print(f"Potential record ID collisions: {len(conflicts)} (advisory)")
    for rid, versions in sorted(conflicts.items()):
        print(rid)
        for (path, blob), refs in sorted(versions.items()):
            print(f"  {path} ({blob[:12]})  {', '.join(sorted(refs))}")


if __name__ == "__main__":
    main()

"""Report potential record ID collisions across local Git refs."""
import argparse
from collections import defaultdict
import os
from pathlib import PurePosixPath
import subprocess

from validate import RECORD_DIRS


def git(*args, resolving=None):
    result = subprocess.run(["git", *args], capture_output=True, env={**os.environ, "LC_ALL": "C"})
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip()
        raise ValueError(f"git {' '.join(args)}: {detail or 'comparison failed'}")
    # rev-parse can exit 0 and choose one of several refs. Keep unrelated
    # stderr (for example GIT_TRACE) separate from this C-locale warning.
    if resolving is not None and b"warning: refname " in result.stderr:
        raise ValueError(f"ambiguous ref {resolving!r}, use a full ref name or commit ID")
    return result.stdout.decode(errors="surrogateescape")


def resolve(ref):
    return git("-c", "core.warnAmbiguousRefs=true", "rev-parse", "--verify",
               "--end-of-options", f"{ref}^{{commit}}", resolving=ref).strip()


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

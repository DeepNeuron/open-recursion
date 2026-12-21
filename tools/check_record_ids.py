"""Report potential record ID collisions across local Git refs."""
import argparse
from collections import defaultdict
from pathlib import PurePosixPath

from validate import RECORD_DIRS, git_output, resolve_commit, unique_merge_base


def is_record(path):
    return path.parent.as_posix() in RECORD_DIRS and path.suffix == ".yaml"


def linked_roots(commits):
    """Detect linked directories even when only their contents changed."""
    # Only fixed directory names and resolved commit IDs enter this line protocol.
    requests = [(rev, name) for rev in sorted(commits) for name in RECORD_DIRS]
    queries = "".join(f"{rev}:{name}\n" for rev, name in requests)
    kinds = git_output("cat-file", "--batch-check=%(objecttype)", stdin=queries.encode()).splitlines()
    if len(kinds) != len(requests):
        raise ValueError("incomplete record directory lookup")
    # A directory link is stored as a blob, an ordinary directory as a tree.
    return {rev for (rev, _), kind in zip(requests, kinds) if kind == "blob"}


def resolve_link(commit, path, kind):
    """Resolve against Git's tree only. Never open the working tree or an external path."""
    query = f"{commit}:{path}\0".encode(errors="surrogateescape")
    answer = git_output("cat-file", "--batch-check", "--follow-symlinks", "-z", stdin=query)
    fields = answer.split()
    # Git can exit successfully and describe a dangling, external or
    # cyclic link in place of the requested object.
    if len(fields) != 3 or fields[1] != kind or len(fields[0]) != len(commit):
        raise ValueError(f"cannot resolve {commit[:12]}:{str(path)!r} to a committed {kind}")
    return fields[0]


def entries(tree):
    for entry in tree.split("\0"):
        if entry:
            metadata, name = entry.split("\t", 1)
            mode, _, oid = metadata.split()
            yield PurePosixPath(name), mode, oid


def records(commit):
    """Map governed filenames to Git modes and objects without checking out a proposal."""
    tree = git_output("ls-tree", "--full-tree", "-r", "-z", commit, "--", *RECORD_DIRS)
    files = {}
    for path, mode, oid in entries(tree):
        if mode == "120000" and str(path) in RECORD_DIRS:
            directory = resolve_link(commit, path, "tree")
            children = git_output("ls-tree", "--full-tree", "-z", directory)
            for child, child_mode, blob in entries(children):
                if child_mode != "040000" and is_record(path / child):
                    files[path / child] = (child_mode, blob)
        elif is_record(path):
            files[path] = (mode, oid)
    return files


def record_object(commit, path, mode, oid):
    if mode == "120000":
        return resolve_link(commit, path, "blob")
    return oid


def added_records(ancestor, tip, linked=None):
    if linked is None:
        linked = linked_roots({ancestor, tip})
    # Git's ordinary diff cannot see through a linked directory. Compare
    # its listed names so an edit still does not claim a new identifier.
    if ancestor in linked or tip in linked:
        previous = records(ancestor)
        for path, entry in records(tip).items():
            if path not in previous:
                yield path, record_object(tip, path, *entry)
        return

    # Root the comparison even when called from a subdirectory. A rename
    # claims its new filename regardless of the old file's contents.
    paths = [f":(top,literal){directory}" for directory in RECORD_DIRS]
    changes = git_output("diff-tree", "-r", "-z", "--raw", "--no-commit-id",
                         "--no-relative", "--no-renames", "--no-abbrev", "--ignore-submodules=none",
                         "--diff-filter=A", ancestor, tip, "--", *paths)
    # Raw -z additions alternate metadata and a literal pathname.
    fields = iter(changes.split("\0"))
    while header := next(fields):
        _, mode, _, blob, _ = header.split()
        path = PurePosixPath(next(fields))
        if is_record(path):
            yield path, record_object(tip, path, mode, blob)


def collisions(base, refs):
    base_commit = resolve_commit(base)
    comparisons = []
    commits = set()
    for ref in dict.fromkeys(refs):
        tip = resolve_commit(ref)
        ancestor = unique_merge_base(base_commit, tip)
        comparisons.append((ref, ancestor, tip))
        commits.update((ancestor, tip))
    linked = linked_roots(commits)

    claims = defaultdict(dict)
    for ref, ancestor, tip in comparisons:
        for path, blob in added_records(ancestor, tip, linked):
            claims[path.stem].setdefault((path, blob), []).append(ref)

    # An ID may have landed on the base since a proposal branched off.
    for path, entry in records(base_commit).items():
        if path.stem in claims:
            blob = record_object(base_commit, path, *entry)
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

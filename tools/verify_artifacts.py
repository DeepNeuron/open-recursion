#!/usr/bin/env python3
"""Compare a result manifest with a local directory of artifacts, offline."""
import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path, PureWindowsPath

import yaml

from validate import check_artifact_manifest, check_result_strings, load_schemas, load_yaml


def require_entry(parent, name, listings):
    """Check exact spelling even when the filesystem accepts aliases."""
    # Descriptors can be reused between rows. Cache by directory identity
    # for this one stable bundle, never by descriptor number.
    info = os.fstat(parent)
    key = (info.st_dev, info.st_ino)
    if key not in listings:
        listings[key] = set(os.listdir(parent))
    if name not in listings[key]:
        raise FileNotFoundError(name)


def relative_parts(name):
    """Return the exact path components, or None for a refused spelling."""
    parts = name.split("/")
    if (PureWindowsPath(name).drive or "\\" in name or "\0" in name
            or any(p in ("", ".", "..") for p in parts)):
        return None
    return parts


def local_sha256(root_fd, name, *, listings=None):
    """Walk from an open directory without following links in the manifest."""
    parts = relative_parts(name)
    if parts is None:
        raise ValueError("expected a relative file path")

    if listings is None:
        listings = {}
    flags = os.O_RDONLY | os.O_NOFOLLOW
    parent = root_fd
    try:
        for part in parts[:-1]:
            require_entry(parent, part, listings)
            # Once the child is open, it anchors the next lookup. Keep the
            # caller's root for later rows, but release each intermediate.
            previous = parent
            parent = os.open(part, flags | os.O_DIRECTORY, dir_fd=previous)
            if previous != root_fd:
                os.close(previous)
        leaf = parts[-1]
        require_entry(parent, leaf, listings)
        info = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("expected a regular file")
        fd = os.open(leaf, flags | os.O_NONBLOCK, dir_fd=parent)
        try:
            opened = os.fstat(fd)
            if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened):
                raise ValueError("file changed while opening")
            digest = hashlib.sha256()
            while chunk := os.read(fd, 1024 * 1024):
                digest.update(chunk)
            return digest.hexdigest()
        finally:
            os.close(fd)
    finally:
        if parent != root_fd:
            os.close(parent)


def url_directory(value):
    """An exact directory prefix, never a request or a URL to normalize."""
    if not re.fullmatch(r"https://[^/?#\s\\]+/(?:[^?#\s\\]*/)?", value):
        raise argparse.ArgumentTypeError("expected an HTTPS directory ending in / without query or fragment")
    return value


def mapping_conflicts(rows):
    """Which URLs and relative paths require different bytes at one local name?"""
    groups = {}
    for index, row in enumerate(rows):
        name = row.get("local_path", row["path"])
        groups.setdefault(name, []).append(index)

    conflicts = []
    for name, indices in groups.items():
        # Only the prefix mapping can bring distinct spellings together.
        # A refused URL suffix can still be visible as an attempted local_path.
        if len(indices) < 2 or len({rows[i]["path"] for i in indices}) == 1:
            continue
        if relative_parts(name) is None:
            continue
        if len({rows[i]["expected"] for i in indices}) > 1:
            conflicts.append({"local_path": name, "artifact_indices": indices})
    return conflicts


def check(root_fd, item, url_prefix=None, *, listings=None, digests=None):
    name = item["path"]
    row = {"path": name, "expected": item["sha256"]}
    try:
        if url_prefix is not None and name.startswith("https://"):
            if not name.startswith(url_prefix):
                raise ValueError("URL does not match --url-prefix")
            name = name[len(url_prefix):]
            if "?" in name or "#" in name:
                raise ValueError("URL query and fragment are unsupported")
            row["local_path"] = name
        # Compare every declaration for this exact local path with the
        # same observed bytes. Only successful reads populate the cache.
        if digests is None:
            digests = {}
        if name not in digests:
            digests[name] = local_sha256(root_fd, name, listings=listings)
        row["actual"] = digests[name]
    except FileNotFoundError:
        row["status"] = "missing"
    except (OSError, ValueError) as exc:
        row.update(status="unreadable", reason=getattr(exc, "strerror", None) or str(exc))
    else:
        row["status"] = "matches" if row["actual"] == row["expected"] else "mismatch"
    return row


def result_path(value):
    # Path("RES-0001.yaml/.") would silently select the regular file.
    if os.path.basename(value) in ("", ".", ".."):
        raise argparse.ArgumentTypeError("expected a result file path")
    return Path(value)


def main(argv=None):
    from cli_paths import ReportRoot

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url-prefix", type=url_directory, action="append",
                        help="map an exact HTTPS directory prefix to the artifact root, offline")
    parser.add_argument("result", type=result_path)
    parser.add_argument("--artifact-root", action=ReportRoot, required=True)
    args = parser.parse_args(argv)
    if args.url_prefix and len(set(args.url_prefix)) > 1:
        parser.error("conflicting --url-prefix values")
    prefix = args.url_prefix[0] if args.url_prefix else None
    if (not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY")
            or os.listdir not in os.supports_fd):
        parser.error("requires POSIX directory descriptors and O_NOFOLLOW")
    try:
        schemas = load_schemas(Path(__file__).resolve().parents[1])
        result = load_yaml(args.result)
        error = schemas.first_error("result", result)
        if error:
            parser.error(f"invalid result at {error.json_path}: {error.message}")
        check_result_strings(result, args.result, "id")
        check_artifact_manifest(result, args.result)
        if args.result.name != result["id"] + ".yaml":
            parser.error("result filename must match the record id")
        # The spelling supplied on the command line may be an alias.
        if not any(p.name == args.result.name for p in args.result.parent.iterdir()):
            parser.error("result filename must match the spelling on disk")
        root = os.open(args.artifact_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    try:
        listings = {}
        digests = {}
        rows = [check(root, item, prefix, listings=listings, digests=digests)
                for item in result["reproduction"]["artifacts"]]
    finally:
        os.close(root)
    ok = bool(rows) and all(row["status"] == "matches" for row in rows)
    report = {"id": result["id"], "all_match": ok, "artifacts": rows}
    if prefix is not None:
        conflicts = mapping_conflicts(rows)
        if conflicts:
            report["mapping_conflicts"] = conflicts
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

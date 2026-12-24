#!/usr/bin/env python3
"""Compare a result manifest with a local directory of artifacts, offline."""
import argparse
import hashlib
import json
import os
import stat
from contextlib import ExitStack
from pathlib import Path, PureWindowsPath

import yaml

from validate import check_artifact_manifest, check_result_strings, load_schemas, load_yaml


def local_sha256(root_fd, name):
    """Walk from an open directory without following links in the manifest."""
    parts = name.split("/")
    if (PureWindowsPath(name).drive or "\\" in name or "\0" in name
            or any(p in ("", ".", "..") for p in parts)):
        raise ValueError("expected a relative file path")

    flags = os.O_RDONLY | os.O_NOFOLLOW
    with ExitStack() as stack:
        parent = root_fd
        for part in parts[:-1]:
            parent = os.open(part, flags | os.O_DIRECTORY, dir_fd=parent)
            stack.callback(os.close, parent)
        leaf = parts[-1]
        info = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("expected a regular file")
        fd = os.open(leaf, flags | os.O_NONBLOCK, dir_fd=parent)
        stack.callback(os.close, fd)
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened):
            raise ValueError("file changed while opening")
        digest = hashlib.sha256()
        while chunk := os.read(fd, 1024 * 1024):
            digest.update(chunk)
        return digest.hexdigest()


def check(root_fd, item):
    row = {"path": item["path"], "expected": item["sha256"]}
    try:
        row["actual"] = local_sha256(root_fd, item["path"])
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
    parser.add_argument("result", type=result_path)
    parser.add_argument("--artifact-root", action=ReportRoot, required=True)
    args = parser.parse_args(argv)
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY"):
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
        root = os.open(args.artifact_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    try:
        rows = [check(root, item) for item in result["reproduction"]["artifacts"]]
    finally:
        os.close(root)
    ok = bool(rows) and all(row["status"] == "matches" for row in rows)
    print(json.dumps({"id": result["id"], "all_match": ok, "artifacts": rows}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

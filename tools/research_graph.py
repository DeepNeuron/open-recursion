"""Trace dependencies and downstream reviews from a research record."""
import argparse
import json
import re
from pathlib import Path

import yaml

from collections import defaultdict

from validate import load_schemas, load_yaml

ROOT = Path(__file__).resolve().parents[1]


KINDS = (
    ("hypotheses", "hypothesis", None),
    ("prereg", "prereg", "hypothesis"),
    ("results", "result", "prereg"),
    ("verifications", "verification", "target"),
)


def walk(start, links):
    seen = {start}
    pending = [start]
    while pending:
        for neighbor in links[pending.pop()]:
            if neighbor not in seen:
                seen.add(neighbor)
                pending.append(neighbor)
    return seen - {start}


def report(record_id, root):
    schemas = load_schemas(ROOT)
    nodes = {}
    parents, children = defaultdict(set), defaultdict(set)
    edges = []
    names = {entry.name for entry in root.iterdir()}
    folders = {folder for folder, _, _ in KINDS}
    for name in sorted(names):
        expected = name.casefold()
        if expected in folders and expected != name:
            raise ValueError(f"Unexpected {name}, expected {expected}/")
    for folder, kind, field in KINDS:
        if folder not in names:
            continue
        paths = sorted((root / folder).iterdir())
        for path in paths:
            if path.suffix not in (".yaml", ".yml"):
                continue
            data = load_yaml(path)
            if (path.suffix != ".yaml" or not schemas[kind].is_valid(data)
                    or data["id"] != path.stem):
                raise ValueError(f"Invalid record: {path.name}")
            key = data["id"]
            nodes[key] = {k: data[k] for k in ("status", "outcome") if k in data}
            if field:
                source = data[field]
                parents[key].add(source)
                children[source].add(key)
                edges.append({"from": source, "to": key, "field": field})
    if record_id not in nodes:
        raise ValueError("Unknown record")
    up = walk(record_id, parents)
    down = walk(record_id, children)
    scope = up | down | {record_id}
    for key in scope - nodes.keys():
        # Verifications can also target records this graph never indexes.
        if re.fullmatch(r"(?:H|PRE|RES|VER)-[0-9]{4}", key):
            nodes[key] = {"missing": True}
        else:
            nodes[key] = {"out_of_scope": True}
    return {
        "focus": record_id, "upstream": sorted(up), "downstream": sorted(down),
        "nodes": {key: nodes[key] for key in sorted(scope)},
        "edges": [e for e in edges if e["from"] in scope and e["to"] in scope],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record_id")
    parser.add_argument("--root", action="append")
    args = parser.parse_args()
    roots = args.root or []
    if any(not root for root in roots):
        parser.error("expected a nonempty --root (use '.' for the current directory)")
    if len(set(roots)) > 1:
        parser.error("conflicting --root arguments")
    root = Path(roots[0]) if roots else ROOT
    try:
        output = report(args.record_id, root)
        print(json.dumps(output, indent=2, sort_keys=True))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()

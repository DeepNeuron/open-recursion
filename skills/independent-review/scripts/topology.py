"""EVI-002.1: compare the declared structure of two checks on one target."""

import argparse
from collections import Counter
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import sys


SOURCES = {"run", "log", "dataset", "scorer", "plan", "prior-review", "artifact"}
STEPS = {"inspect", "calculate", "compare", "execute", "verdict"}


def unique_keys(items):
    obj = {}
    for key, value in items:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def text(value):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError("expected nonblank, trimmed text")
    return value


def fields(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError(f"expected fields {', '.join(keys)}")


def profile(review):
    fields(review, ("id", "target", "complete", "nodes"))
    text(review["id"])
    text(review["target"])
    nodes = review["nodes"]
    if not isinstance(review["complete"], bool) or not isinstance(nodes, dict):
        raise ValueError("expected boolean complete and a nodes object")

    parents = {}
    refs = set()
    for name, node in nodes.items():
        text(name)
        if not isinstance(node, dict):
            raise ValueError("expected a node object")
        kind = text(node.get("kind"))
        if kind in SOURCES:
            fields(node, ("kind", "ref"))
            ref = kind, text(node["ref"])
            if ref in refs:
                raise ValueError("reuse a single node for a repeated source")
            refs.add(ref)
            parents[name] = []
        elif kind in STEPS:
            fields(node, ("kind", "inputs"))
            inputs = node["inputs"]
            if not isinstance(inputs, list) or not inputs:
                raise ValueError("each step needs an input")
            if any(text(key) not in nodes for key in inputs) or len(set(inputs)) != len(inputs):
                raise ValueError("unresolved or repeated input")
            parents[name] = inputs
        else:
            raise ValueError("unknown node kind")

    if not nodes:
        if review["complete"]:
            raise ValueError("a complete graph cannot be empty")
        return Counter(), refs
    try:
        TopologicalSorter(parents).prepare()
    except CycleError as error:
        raise ValueError("cycle in review graph") from error
    uses = Counter(key for inputs in parents.values() for key in inputs)
    # In a finite DAG a sole sink ensures every node contributes to it.
    sinks = set(nodes) - set(uses)
    verdicts = {key for key, item in nodes.items() if item["kind"] == "verdict"}
    if len(verdicts) != 1 or sinks != verdicts:
        raise ValueError("all nodes must lead to one terminal verdict")

    def label(key):
        return f'{nodes[key]["kind"]}({len(parents[key])},{uses[key]})'

    edges = Counter(
        (label(source), label(dest))
        for dest, inputs in parents.items() for source in inputs
    )
    return edges, refs


def compare(pair):
    fields(pair, ("left", "right"))
    left, right = pair["left"], pair["right"]
    a, refs_a = profile(left)
    b, refs_b = profile(right)
    if left["id"] == right["id"] or left["target"] != right["target"]:
        raise ValueError("expected distinct review IDs for the same target revision")

    report = {
        "metric": "EVI-002.1/v1",
        "target": left["target"],
        "reviews": [left["id"], right["id"]],
        "shared_declared_sources": [
            {"kind": kind, "ref": ref} for kind, ref in sorted(refs_a & refs_b)
        ],
        "similarity": None,
        "distance": None,
        "limit": "Declared structure only. Independence and correctness remain unverified.",
    }
    if not left["complete"] or not right["complete"]:
        return dict(report, status="insufficient", reason="incomplete declaration")

    common = sum((a & b).values())
    union = sum((a | b).values())
    return dict(
        report, status="compared", intersection=common, union=union,
        similarity=common / union, distance=(union - common) / union,
        features=[
            {"from": u, "to": v, "left": a[u, v], "right": b[u, v]}
            for u, v in sorted(a | b)
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?", help="JSON review pair (default stdin)")
    args = parser.parse_args()
    try:
        raw = args.file.read_bytes() if args.file else sys.stdin.buffer.read()
        print(json.dumps(compare(json.loads(raw, object_pairs_hook=unique_keys)), indent=2))
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

"""Compare source localization for two public proofs. No prose labels are inputs."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "math006" / "Representation.lean"
NAMED = ROOT / "Named.lean"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def spans(source, named):
    """Return two nonoverlapping half-open UTF-8 ranges and check exact excerpts."""
    rows = ((21, 22), (23, 24)) if named else ((130, 131), (132, 132))
    data = source.encode()
    lines = data.splitlines(keepends=True)
    out = []
    for i, (lo, hi) in enumerate(rows):
        start = len(b"".join(lines[:lo-1])) + (2 if named else 4)
        end = len(b"".join(lines[:hi]).rstrip())
        require(start < end <= len(data), "missing inference")
        out.append(dict(id=str(i), sourceNodeIds=[str(i)],
                        leanRange=dict(startByte=start, endByte=end),
                        leanExcerpt=data[start:end].decode()))
    return out


def check_sources(base, named):
    """Hold fixed the statement, initial rewrite and actual inference terms."""
    a = base.split("theorem pivot ", 1)[1].split("  calc", 1)[0]
    b = named.split("theorem pivotNamed ", 1)[1].split("  have comparison", 1)[0]
    require(a == b, "statement or initial rewrite changed")
    rows = spans(base, False)
    blocks = spans(named, True)
    for row, block in zip(rows, blocks, strict=True):
        term = row["leanExcerpt"].split(":=", 1)[1].strip()
        body = block["leanExcerpt"].split(":= by\n    exact ", 1)[1]
        require(term == body, "inference term changed")


def measure(source, name, trace, steps, align):
    """Measure localization, withholding credit when the only evidence is shared."""
    require(trace.get("schema") == 1 and trace.get("infoTreeEnabled") is True
            and trace.get("tactics"), "missing trace")
    data = source.encode()
    dr = trace["declarationRange"]
    lo, hi = dr["startByte"], dr["endByte"]
    require(0 <= lo < hi <= len(data) and
            ("theorem " + name.split(".")[-1] + " ") in data[lo:hi].decode(),
            "wrong declaration")
    last = lo
    for step in steps:
        a, b = (step["leanRange"][k] for k in ("startByte", "endByte"))
        require(last <= a < b <= hi and data[a:b].decode() == step["leanExcerpt"],
                "stale or overlapping span")
        last = b
    # Preserve every range for upstream minimal-span selection. Clear references
    # on opaque nodes *before* alignment so another node at the same range
    # cannot lend them its term evidence.
    nodes = [node if node.get("opaque") is False and node.get("termInfoCount", 0) > 0
             else dict(node, referencedDeclarations=[]) for node in trace["tactics"]]
    output = align(source, steps, {name: dict(trace, tactics=nodes)})
    require(len(steps) == len(output["steps"]) == 2, "expected exactly two rows")
    observed = {}
    for obs in output["observations"]:
        if (obs["contextAvailable"] and obs["assignedProofTermsClosed"]
                and obs["assignedProofTermCount"] > 0 and obs["referencedDeclarations"]
                and obs["syntax"].strip() not in {"by", "]"}):
            observed[obs["id"]] = set(obs["referencedDeclarations"])
    first, second = output["steps"]
    common = set(first["overlapObservationIds"]) & set(second["overlapObservationIds"])
    groups = [set(row["containedObservationIds"]) & observed.keys()
              for row in (first, second)]
    require(groups[0].isdisjoint(groups[1]), "double-counted observation")
    refs = [set().union(*(observed[key] for key in group)) for group in groups]
    return {
        "distinguished": sum(bool(refs[i] - refs[1-i]) for i in (0, 1))
                         if all(refs) else 0,
        "overlap_only_shared": sum(bool(common) and row["status"] == "partial_overlap_only"
                                   for row in (first, second)),
    }

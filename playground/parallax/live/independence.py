"""PARALLAX-013. Inspect declared dependencies without inferring independent votes."""
import math
import re
from collections import Counter, defaultdict
from itertools import combinations

from .reconciliation import task

# Public acquisition IDs, model families, retrieval systems and method edges.
LABEL = re.compile(r"[a-z0-9][a-z0-9._:/-]{0,79}")
DIMENSIONS = ("roots", "models", "retrievers", "edges")
REPORTS = ("evidence", "revision")


def validate_lineage(lineage, challenge, history, lookup):
    if not isinstance(lineage, dict) or set(lineage) - {*DIMENSIONS, "via"}:
        raise ValueError("Unknown lineage field.")
    for key, values in lineage.items():
        if not isinstance(values, list) or len(values) > 32:
            raise ValueError("Use a list of at most 32 entries per lineage field.")
        for item in values:
            if key == "via":
                parent = lookup(item)
                if parent["type"] not in REPORTS or task(history, parent) != challenge:
                    raise ValueError("Cite a report from the same challenge.")
            elif not isinstance(item, str) or not LABEL.fullmatch(item):
                raise ValueError("Use lowercase identifiers of up to 80 characters.")
        if len(set(values)) != len(values):
            raise ValueError("Duplicate lineage entry.")


def _errors(history):
    """Pair binary errors only on the same human-scored tasks, keeping the latest correction."""
    latest = {e["target"]: e for e in history if e["type"] == "probe"}
    paired = defaultdict(list)
    for challenge, probe in latest.items():
        role = history[challenge-1]["role"]
        scores = {history[o["ref"]-1]["author"]: int(not o["pass"]) for o in probe["outcomes"]}
        for a, b in combinations(sorted(scores), 2):
            paired[role, a, b].append((scores[a], scores[b], probe["id"]))
    return paired


def _phi(rows):
    n = len(rows)
    x = sum(a for a, _, _ in rows)
    y = sum(b for _, b, _ in rows)
    xy = sum(a*b for a, b, _ in rows)
    denom = math.sqrt(x*(n-x)*y*(n-y))
    return {"n": n, "phi": (n*xy-x*y)/denom if n >= 3 and denom else None,
            "probes": [i for _, _, i in rows]}


def _summarize(challenge, reports, paired):
    seats = {}
    for report in reports:
        seat = seats.setdefault(report["member"], {k: set() for k in DIMENSIONS})
        for key in DIMENSIONS:
            seat[key].update(report[key])
    counts = Counter(r for seat in seats.values() for r in seat["roots"])
    complete = bool(seats) and all(r["status"] == "traced" for r in reports)
    n = len(seats)
    mass = float(n)
    pairs = []
    for a, b in combinations(sorted(seats), 2):
        left, right = seats[a], seats[b]
        shared = {k: sorted(left[k] & right[k]) for k in DIMENSIONS}
        cosine = None
        if complete:
            cosine = len(shared["roots"]) / math.sqrt(len(left["roots"])*len(right["roots"]))
            mass += 2*cosine
        edges = left["edges"] | right["edges"]
        pairs.append(dict(members=[a, b], shared=shared, root_cosine=cosine,
                          method_jaccard=(len(shared["edges"])/len(edges)
                                          if left["edges"] and right["edges"] else None),
                          matched_errors=_phi(paired.get((challenge["role"], a, b), []))))
    return dict(challenge=challenge["id"], role=challenge["role"], reports=reports,
                observers=n, root_counts=dict(sorted(counts.items())), complete=complete,
                effective_observers=n*n/mass if complete else None,
                exclusive_roots={name: sorted(r for r in seat["roots"] if counts[r] == 1)
                                 for name, seat in seats.items()} if complete else None,
                pairs=pairs)


def analyze(history):
    """All citation arcs point backwards. A revision never silently rewires a dependent."""
    replaced = {e["target"] for e in history if e["type"] == "revision"}
    traced = {}
    tasks = defaultdict(list)
    for e in history:
        if e["type"] not in REPORTS:
            continue
        i = e["id"]
        meta = e.get("lineage", {})
        via = meta.get("via", [])
        inherited = [traced[j] for j in via]
        fields = {k: sorted(set(meta.get(k, [])).union(*(r[k] for r in inherited))) for k in DIMENSIONS}
        missing = {j for r in inherited for j in r["missing"]}
        stale = {j for r in inherited for j in r["stale"]}
        if not fields["roots"] and not via:
            missing.add(i)
        if i in replaced:
            stale.add(i)
        status = "stale" if stale else "unknown" if missing else "traced"
        traced[i] = dict(id=i, member=e["author"], via=via, status=status, missing=sorted(missing),
                         stale=sorted(stale), **fields)
        if i not in replaced:
            tasks[task(history, e)].append(traced[i])
    paired = _errors(history)
    return [_summarize(history[t-1], reports, paired) for t, reports in sorted(tasks.items())]

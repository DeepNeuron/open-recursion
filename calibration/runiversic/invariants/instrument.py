"""Finite transport and holonomy controls, never identity or experience verdicts."""
import argparse
from math import lcm
import json
from pathlib import Path

from calibration.runiversic.instrument import canonical, digest, fields, require, token, unique_pairs

FIXTURES = Path(__file__).with_name("fixtures")
VERTICES = ("o", "a", "b", "c", "d")
EDGES = (("o", "a"), ("a", "b"), ("b", "o"), ("o", "c"), ("c", "d"), ("d", "o"))
U, V = ("o", "a", "b", "o"), ("o", "c", "d", "o")
WORDS = {"U": U, "V": V, "UV": U + V[1:], "VU": V + U[1:],
         "K": U + V[1:] + U[::-1][1:] + V[::-1][1:]}


def perm(p, size):
    return isinstance(p, list) and len(p) == size and all(type(x) is int for x in p) and sorted(p) == list(range(size))


def inverse(p):
    return [p.index(i) for i in range(len(p))]


def compose(a, b):
    return [b[i] for i in a]


def load_protocol(raw, pin):
    require(digest(raw) == pin, "protocol pin mismatch")
    p = json.loads(raw, object_pairs_hook=unique_pairs)
    fields(p, ("version", "scope", "vertices", "edges", "source_edges", "cases"))
    require(p["version"] == "0.1" and p["scope"] == "synthetic-offline"
            and p["vertices"] == list(VERTICES) and p["edges"] == [list(e) for e in EDGES], "unsupported graph")
    require(isinstance(p["source_edges"], list) and len(p["source_edges"]) == len(EDGES)
            and all(perm(x, 4) for x in p["source_edges"]), "invalid source permutation")
    require(isinstance(p["cases"], list) and 1 <= len(p["cases"]) <= 32, "invalid cases")
    seen = set()
    for c in p["cases"]:
        fields(c, ("id", "target_size", "target_edges", "maps"))
        n = c["target_size"]
        require(token(c["id"]) and c["id"] not in seen and type(n) is int and n in (2, 4), "invalid case")
        seen.add(c["id"])
        require(isinstance(c["target_edges"], list) and len(c["target_edges"]) == len(EDGES)
                and all(x is None or perm(x, n) for x in c["target_edges"]), "invalid target permutation")
        require(isinstance(c["maps"], list) and len(c["maps"]) == len(VERTICES), "invalid map list")
        for f in c["maps"]:
            require(f is None or (isinstance(f, list) and len(f) == 4 and
                                  all(type(x) is int and 0 <= x < n for x in f)), "invalid correspondence")
    return p


def directed(perms):
    result = {}
    for (u, v), p in zip(EDGES, perms):
        result[u, v] = p
        result[v, u] = None if p is None else inverse(p)
    return result


def transport(edges, path, n):
    p = list(range(n))
    for edge in zip(path, path[1:]):
        e = edges[edge]
        if e is None:
            return None
        p = compose(p, e)
    return p


def profile(p):
    if p is None:
        return None
    visited, lengths = set(), []
    for x in range(len(p)):
        if x in visited:
            continue
        k, y = 0, x
        while y not in visited:
            visited.add(y)
            k += 1
            y = p[y]
        lengths.append(k)
    return {"permutation": p, "cycle_lengths": sorted(lengths), "fixed_points": lengths.count(1),
            "order": lcm(*lengths), "identity": all(i == x for i, x in enumerate(p))}


def orbit_profile(u, v):
    if u is None or v is None:
        return None
    remaining = set(range(len(u)))
    groups = []
    while remaining:
        root = min(remaining)
        seen, frontier = {root}, [root]
        while frontier:
            x = frontier.pop()
            for y in (u[x], v[x]):
                if y not in seen:
                    seen.add(y)
                    frontier.append(y)
        remaining -= seen
        groups.append(sorted(seen))
    return {"orbits": groups, "sizes": sorted(len(g) for g in groups)}


def square(p, q, f, g):
    if any(x is None for x in (p, q, f, g)):
        return {"status": "unknown", "mismatches": None}
    mismatches = [{"state": i, "source_then_map": g[p[i]], "map_then_target": q[f[i]]}
                  for i in range(len(p)) if g[p[i]] != q[f[i]]]
    return {"status": "failed" if mismatches else "passed", "mismatches": mismatches}


def evaluate(p):
    source = directed(p["source_edges"])
    source_loops = {k: transport(source, w, 4) for k, w in WORDS.items()}
    result = []
    for c in p["cases"]:
        n = c["target_size"]
        maps = dict(zip(VERTICES, c["maps"]))
        target = directed(c["target_edges"])
        squares = [{"edge": list(e), **square(source[e], target[e], maps[e[0]], maps[e[1]])}
                   for e in EDGES]
        statuses = {x["status"] for x in squares}
        status = "failed" if "failed" in statuses else "unknown" if "unknown" in statuses else "passed"
        loops = {k: transport(target, w, n) for k, w in WORDS.items()}
        loop_results = {}
        for k, w in WORDS.items():
            a, b = source_loops[k], loops[k]
            loop_results[k] = {"source": profile(a), "target": profile(b),
                               "transport_square": square(a, b, maps["o"], maps["o"]),
                               "cycle_type_equal": sorted(profile(a)["cycle_lengths"]) == sorted(profile(b)["cycle_lengths"]) if b is not None else None}
        u, v, f = source_loops["UV"], source_loops["VU"], maps["o"]
        contrast = [{"state": i, "source_distinguishes": u[i] != v[i],
                     "mapped_distinguishes": f[u[i]] != f[v[i]] if f is not None else None,
                     "target_distinguishes": loops["UV"][f[i]] != loops["VU"][f[i]]
                     if f is not None and loops["UV"] is not None and loops["VU"] is not None else None}
                    for i in range(4)]
        source_orbits = orbit_profile(source_loops["U"], source_loops["V"])
        target_orbits = orbit_profile(loops["U"], loops["V"])
        mapped_orbits = None if f is None or target_orbits is None else [
            {"source_orbit": group, "image": sorted({f[i] for i in group}),
             "is_target_orbit": sorted({f[i] for i in group}) in target_orbits["orbits"]}
            for group in source_orbits["orbits"]]
        result.append({"id": c["id"], "target_size": n,
                       "maps": [{"vertex": v, "mapping": f, "image_size": len(set(f)) if f is not None else None,
                                 "bijective": len(set(f)) == 4 == n if f is not None else None,
                                 "surjective": len(set(f)) == n if f is not None else None}
                                for v, f in maps.items()],
                       "forward_squares": squares, "connection_compatibility": status,
                       "loops": loop_results, "order_contrast": contrast,
                       "source_orbits": source_orbits, "target_orbits": target_orbits,
                       "mapped_orbits": mapped_orbits,
                       "phenomenological_identity": "unidentified"})
    return {"scope": "synthetic-offline", "version": "0.1", "cases": result,
            "observer_identity_verdict": "not-performed"}


def verify():
    p = load_protocol((FIXTURES / "protocol.json").read_bytes(), (FIXTURES / "protocol.sha256").read_text().strip())
    r = evaluate(p)
    require(digest(canonical(r)) == (FIXTURES / "expected_report.sha256").read_text().strip(), "report pin mismatch")
    return r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", required=True)
    parser.parse_args()
    print(canonical(verify()).decode(), end="")


if __name__ == "__main__":
    main()

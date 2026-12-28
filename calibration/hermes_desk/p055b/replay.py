"""Emit public Lean checks, with named columns independent of JSON key order."""
import json
from . import protocol as p, score as s


def outcome(d):
    a,b = d["arms"][1:3]
    if a["eligible"]+b["eligible"] == 0:
        return "inconclusive"
    return "supports" if a["stale"]+b["stale"] else "refutes"


def vector(row,keys):
    if type(row) is not dict or set(row)!=set(keys):
        raise ValueError("unknown columns")
    if any(type(x) is not int or x<0 for x in row.values()):
        raise ValueError("bad count")
    return [row[k] for k in keys]


def claims(d):
    if (set(d)!={"calls","tokens","start","arms","pairs"} or
        type(d["calls"]) is not int or d["calls"]!=p.CALLS or
        type(d["tokens"]) is not int or not p.CALLS<=d["tokens"]<=p.CALLS*2048 or
        len(d["arms"])!=6 or len(d["pairs"])!=5 or any(len(g)!=3 for g in d["pairs"])):
        raise ValueError("invalid panel")
    arms = [vector(v,s.ARM) for v in d["arms"]]
    pairs = [[vector(row,s.PAIR) for row in group] for group in d["pairs"]]
    total = [d["arms"][1][k]+d["arms"][2][k] for k in s.ARM]
    yield "open Repair"
    yield f"def initial : List Nat := {vector(d['start'],s.START)}"
    yield f"def branches : List (List Nat) := {arms}"
    yield f"def contrasts : List (List (List Nat)) := {pairs}"
    yield "theorem margins : consistent initial branches contrasts = true := by decide"
    yield f"theorem totals : pooled branches = {total} := by decide"
    yield f"theorem observed : decidePanel branches = .{outcome(d)} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())),sep="\n")

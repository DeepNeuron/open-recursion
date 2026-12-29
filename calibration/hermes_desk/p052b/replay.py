"""Translate typed public margins to Lean, preserving the registered field order."""
import json
from . import protocol as p, score as s


def integer(n):
    if type(n) is not int or n < 0:
        raise ValueError("invalid count")
    return str(n)


def vector(d, keys, left="[", right="]"):
    if not isinstance(d, dict) or set(d) != set(keys):
        raise ValueError("unexpected fields")
    return left + ", ".join(integer(d[k]) for k in keys) + right


def outcome(d):
    r = d["roles"]
    if not r["any_read"]:
        return "inconclusive"
    return "supports" if r["any_gap"] else "refutes"


def claims(d):
    if (set(d) != {"roles", "tokens", "calls", "positions", "masks", "drafts"}
            or integer(d["calls"]) != str(p.CALLS)
            or not p.CALLS <= int(integer(d["tokens"])) <= 2048*p.CALLS
            or [len(d[k]) for k in ("positions", "masks", "drafts")] != [4,16,5]):
        raise ValueError("incomplete report")
    yield "open Repair"
    yield "def roster : Roles := " + vector(d["roles"], s.ROLES, "⟨", "⟩")
    cells = [vector(c, s.POSITION, "⟨", "⟩") for c in d["positions"]]
    yield "def positions : List Position := [" + ",\n".join(cells) + "]"
    for key, names in [("masks", s.MASK), ("drafts", s.DRAFT)]:
        rows = [vector(c, names) for c in d[key]]
        yield f"def {key} : List (List Nat) := [" + ",\n".join(rows) + "]"
    yield "theorem margins : consistent roster positions masks drafts = true := by decide"
    yield f"theorem observed : verdict positions = .{outcome(d)} := by decide"
    for field, attr in (("read_pair","read"), ("gap","missed"), ("strong_gap","strong"),
                        ("recognized_success","success"), ("read_block","readVeto"),
                        ("linked_pair","linked"), ("direct_pair","direct")):
        count = sum(t[field] for t in d["positions"])
        yield f"theorem count_{attr} : total positions Position.{attr} = {count} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())), sep="\n")
    print("""theorem unchanged : total positions Position.keep = 10 ∧
    total positions Position.swap = 14 ∧ total positions Position.reverseEdit = 0 ∧
    total positions Position.linked = 0 := by decide
theorem opportunity : total positions Position.read = 3 ∧
    total positions Position.missed = 2 ∧ total positions Position.controlled = 2 ∧
    total positions Position.veto = 0 ∧ positions[0]!.read = 3 := by decide
theorem truthTables : [0,1,3,2].map (frameHits masks) = [26,46,11,9] := by decide
theorem singleVeto : ((List.range 4).map fun k => masks[bad k]![2]!).sum = 24 := by decide
theorem singleAll : ((List.range 4).map fun k => masks[bad k]![0]!).sum = 22 := by decide""")

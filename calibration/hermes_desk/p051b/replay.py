"""Validate the public shape and emit arithmetic obligations for Lean."""
import json

from . import protocol as p, score as s
from ..p050b.replay import integer, struct


def claims(data):
    if (set(data) != {"calls", "tokens", "roles", "blocks", "mask_yes"}
            or integer(data["calls"]) != str(p.CALLS)
            or not p.CALLS <= int(integer(data["tokens"])) <= 2048*p.CALLS
            or len(data["blocks"]) != 12 or len(data["mask_yes"]) != 16):
        raise ValueError("incomplete report")
    cells = [struct(b, s.FIELDS) for b in data["blocks"]]
    masks = ", ".join(map(integer, data["mask_yes"]))
    yield "open Scope"
    yield "def roster : Counts := " + struct(data["roles"], s.ROLES)
    yield "def cells : List Cell := [" + ",\n".join(cells) + "]"
    yield "def masks : List Nat := [" + masks + "]"
    yield "theorem margins : consistent roster cells masks = true := by decide"
    result = "true" if data["roles"]["any_witness"] else "false"
    yield f"theorem observed : supported cells = {result} := by decide"
    for attr, field in [("hit", "witness"), ("invalid", "bad_exact"),
                        ("matched", "matched"), ("strictHit", "matched_accept_both")]:
        count = sum(b[field] for b in data["blocks"])
        yield f"theorem count_{attr} : total cells Cell.{attr} = {count} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())), sep="\n")
    print("""theorem focused : total cells Cell.focus = 11 ∧
    total cells Cell.focusYes = 10 ∧ total cells Cell.isolated = 0 := by decide
theorem localCounts : total cells Cell.goodStep = 197 ∧
    total cells Cell.badStep = 175 ∧ total cells Cell.clean = 24 := by decide
theorem arrows : total (cells.take 6) Cell.badStep = 108 ∧
    total (cells.take 6) Cell.goodStep = 27 := by decide
theorem acceptance : total cells Cell.yesBad = 113 ∧
    total cells Cell.dissent = 94 ∧ total cells Cell.globalPair = 4 := by decide
theorem supplied : masks[15]! = 6 ∧
    masks[7]! + masks[11]! + masks[13]! + masks[14]! = 22 := by decide""")

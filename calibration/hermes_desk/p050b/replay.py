"""Generate Lean claims in the published field order and validate the schema."""
import json

from . import protocol as p, score as s


def integer(n):
    if type(n) is not int or n < 0:
        raise ValueError("invalid count")
    return str(n)


def struct(data, keys):
    if set(data) != set(keys):
        raise ValueError("unexpected fields")
    return "⟨" + ", ".join(integer(data[k]) for k in keys) + "⟩"


def claims(data):
    if (set(data) != {"calls", "tokens", "roles", "blocks", "confusion"}
            or integer(data["calls"]) != str(p.CALLS)
            or not p.CALLS <= int(integer(data["tokens"])) <= 2048*p.CALLS
            or len(data["blocks"]) != 12 or len(data["confusion"]) != 5
            or any(len(row) != 5 for row in data["confusion"])):
        raise ValueError("incomplete report")
    cells = [struct(b, s.FIELDS) for b in data["blocks"]]
    matrix = ["[" + ", ".join(map(integer, row)) + "]" for row in data["confusion"]]
    yield "open Integrity"
    yield "def roster : Roles := " + struct(data["roles"], s.ROLES)
    yield "def cells : List Cell := [" + ",\n".join(cells) + "]"
    yield "def locations : List (List Nat) := [" + ", ".join(matrix) + "]"
    yield "theorem margins : consistent roster cells locations = true := by decide"
    result = "true" if data["roles"]["transfer"] else "false"
    yield f"theorem observed : supported roster = {result} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())), sep="\n")
    # Separate descriptive observations from the registered decision rule.
    print("theorem pooledFactorization : factors locations = true := by decide")
    print("theorem overlap : total cells Cell.jointBad = 1 := by decide")

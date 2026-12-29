"""Rebuild public Lean obligations with a fixed schema and field order."""
import json
from . import protocol as p, score as s


def integer(n):
    if type(n) is not int or n < 0:
        raise ValueError("invalid count")
    return str(n)


def vector(d, keys):
    if not isinstance(d, dict) or set(d) != set(keys):
        raise ValueError("unexpected fields")
    return "[" + ", ".join(integer(d[k]) for k in keys) + "]"


def outcome(d):
    r = d["roles"]
    if not r["eligible"]:
        return "inconclusive"
    return "supports" if r["gap"] else "refutes"


def totals(d, arm):
    hits = regret = 0
    for (damage, price), row in zip(p.GRID, d["cells"], strict=True):
        if price != damage:
            n = row[arm] if price < damage else 12-row[arm]
            hits += n
            regret += abs(damage-price)*(12-n)
    return hits, regret


def claims(d):
    if (set(d) != {"roles","tokens","calls","cells","pairs","both_orders","curves"}
            or integer(d["calls"]) != str(p.CALLS)
            or not p.CALLS <= int(integer(d["tokens"])) <= 2048*p.CALLS
            or [len(d[k]) for k in ("cells","pairs","both_orders","curves")] != [18,3,3,3]):
        raise ValueError("incomplete report")
    yield "open Cost"
    yield "def roster : List Nat := " + vector(d["roles"], s.ROLES)
    for key, names in [("cells",s.CELL), ("pairs",s.PAIR), ("both_orders",s.BOTH), ("curves",s.CURVE)]:
        rows = [vector(c, names) for c in d[key]]
        yield f"def {key} : List (List Nat) := [" + ",\n".join(rows) + "]"
    yield "theorem margins : consistent roster cells pairs both_orders curves = true := by decide"
    yield f"theorem observed : verdict pairs = .{outcome(d)} := by decide"
    for j, arm in enumerate(p.ARMS):
        hits, cost = totals(d, arm)
        yield (f"theorem scores_{arm} : strictHits cells {j} = {hits} ∧ "
               f"excess cells {j} = {cost} := by decide")
    for j, field in enumerate(s.PAIR):
        n = sum(row[field] for row in d["pairs"][:2])
        yield f"theorem primary_{field} : nPrimary pairs {j} = {n} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())), sep="\n")
    print("""theorem faultComparisons : curves[1]![0]! + curves[2]![0]! = 24 := by decide
theorem overpricedSwaps : part cells over 3 = 48 ∧ part cells over 1 = 43 := by decide
theorem cheapDecisions : part cells under 0 = 60 ∧ part cells under 8 = 15 := by decide
theorem subgroupLosses :
    expense cells 1 false = 254 ∧ expense cells 3 false = 150 ∧
    expense cells 1 true = 194 ∧ expense cells 3 true = 202 := by decide""")

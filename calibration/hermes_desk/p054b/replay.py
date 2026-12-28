"""Public arithmetic checks. Public aggregates cannot reconstruct private replies."""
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


def series(d, offset=1):
    # Count one checkpoint for each rescue, two for each double failure.
    def cost(i):
        v = d["cells"][i]
        return v["rescued"] + 2*v["failed_twice"]
    return [cost(offset+2*i)+cost(offset+2*i+6) for i in range(3)]


def supported(d):
    a,b,c = series(d)
    return a <= b <= c and a < c


def claims(d):
    keys = ("cells","crossed","matched","prices")
    if (set(d) != {"roles","calls","tokens",*keys} or integer(d["calls"]) != str(p.CALLS)
            or not p.CALLS <= int(integer(d["tokens"])) <= 2048*p.CALLS
            or [len(d[k]) for k in keys] != [24,12,8,4]):
        raise ValueError("incomplete report")
    yield "open Thickness"
    yield "def roster : List Nat := " + vector(d["roles"],s.ROLES)
    for k,names in zip(keys,(s.CELL,s.CROSS,s.MATCH,s.PRICE),strict=True):
        data = [vector(row,names) for row in d[k]]
        yield f"def {k} : List (List Nat) := [" + ",\n".join(data) + "]"
    yield "theorem margins : consistent roster cells crossed matched prices = true := by decide"
    for name,cols in zip(keys,(s.CELL,s.CROSS,s.MATCH,s.PRICE),strict=True):
        sums = [sum(row[k] for row in d[name]) for k in cols]
        yield f"theorem sum_{name} : totals {name} {len(cols)} = {sums} := by decide"
    match = [d["matched"][1][k] + d["matched"][3][k] for k in s.MATCH]
    yield f"theorem endpoints : plus matched[1]! matched[3]! = {match} := by decide"
    for i in (0,1,12,13):
        yield f"theorem series_{i} : series cells {i} = {series(d,i)} := by decide"
    a,b,c = series(d)
    y = str(supported(d)).lower()
    z = str(supported(d) and b-a == c-b).lower()
    yield f"theorem observed : ordered (series cells 1) = {y} := by decide"
    yield f"theorem proportional : linearRise (series cells 1) = {z} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())), sep="\n")

"""Public replay without individual lessons or answers."""
import json
from pathlib import Path

from . import panel as p


def fields(obj, keys):
    if type(obj) is not dict or set(obj) != set(keys):
        raise ValueError("unexpected fields")


def bound(value, top):
    if type(value) is not int or not 0 <= value <= top:
        raise ValueError("invalid count")
    return value


def replay(data):
    fields(data, ("calls", "tokens", "capped", "arms", "gain", "loss", "blank",
                  "changed", "repeat_drift"))
    if (bound(data["calls"], p.CALLS) != p.CALLS or
            bound(data["tokens"], p.CALLS*2048) < p.CALLS):
        raise ValueError("incomplete panel")
    for k in ("blank", "capped", "changed", "repeat_drift"):
        bound(data[k], 18 if k in ("blank", "capped") else 6)
    arms = data["arms"]
    fields(arms, p.ARMS)
    yield "namespace Teach"
    for i in range(6):
        rows = [f"0{c.before}{c.immediate}{c.later}" for c in p.cases(i)]
        yield (f"example : ({json.dumps(rows)} : List String).all (fun s => "
               "s.length == 4) = true := by decide")
        yield (f"example : ({json.dumps(p.ANSWERS)} : List String).all (fun a => "
               f"({json.dumps(rows)} : List String).countP "
               "(fun s => Memory.target s.toList == a.toList) == 1) = true := by native_decide")
    for cell in arms.values():
        fields(cell, ("pairs", "exact", "flips"))
        a, b, c = [bound(cell[k], top) for k, top in (("pairs", 24), ("exact", 48), ("flips", 24))]
        if not (2*a <= b <= 2*a+c and a+c <= 24):
            raise ValueError("impossible single and paired scores")
        yield f"example : 2*{a} ≤ {b} ∧ {b} ≤ 2*{a}+{c} ∧ {a}+{c} ≤ 24 := by decide"
    r, s, u = [arms[k]["pairs"] for k in ("retained", "reset", "none")]
    g, l = bound(data["gain"], r), bound(data["loss"], s)
    if r+l != s+g or r+l > 24:
        raise ValueError("paired balance")
    yield f"example : {r}+{l} = {s}+{g} ∧ {r}+{l} ≤ 24 := by decide"
    verdict = str(r > max(s, u, 6)).lower()
    yield f"theorem observed : support {r} {s} {u} = {verdict} := by decide"
    yield "end Teach"


if __name__ == "__main__":
    print("\n".join(replay(json.loads(Path(__file__).with_name("pooled.json").read_text()))))

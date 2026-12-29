"""Replay aggregate constraints and emit closed Lean checks. No per-role answers."""
import json

from . import protocol as p, score


def require(ok):
    if not ok:
        raise ValueError("inconsistent aggregate")


def counts(d, keys, n):
    require(isinstance(d,dict) and set(d) == set(keys))
    require(all(type(x) is int and x >= 0 for x in d.values()) and sum(d.values()) == n)
    return [d[k] for k in keys]


def pair(v, limit):
    require(type(v) is list and len(v) == 2 and all(type(x) is int and 0 <= x <= limit for x in v))


def claims(d):
    require(set(d) == {"calls","tokens","skills","profiles","copy"})
    require(type(d["calls"]) is int and d["calls"] == p.CALLS)
    require(type(d["tokens"]) is int and p.CALLS <= d["tokens"] <= p.CALLS*2048)
    h = d["profiles"]
    values = counts(h,score.MASKS,24)
    w,l,v = score.decision(h)
    yield "namespace Conditional.Release"
    yield f"def panel : Hist := {values}"
    yield f"example : panel.sum = 24 ∧ wins panel = {w} ∧ losses panel = {l} := by native_decide"
    yield f"theorem observed : verdict panel = .{v} := by native_decide"
    yield "example : verdict panel = result (count panel 16) (count panel 4) := by native_decide"
    eligible = sum(n for k,n in h.items() if k[2:4] == "11")
    transferred = sum(n for k,n in h.items() if k.endswith("111"))
    ratio = f"some ({transferred},{eligible})" if eligible else "none"
    yield f"example : ratio (count panel 7) (count panel 6) = {ratio} := by native_decide"
    require(set(d["skills"]) == set(p.SKILLS))
    for i,name in enumerate(p.SKILLS):
        cell = d["skills"][name]
        require(set(cell) == {"tables","forms","positions","exact","cue_switch","cue_solved"})
        hist = counts(cell["tables"],score.CODES,24)
        exact = hist[3]
        require(exact == sum(n for k,n in h.items() if k[i] == "1"))
        for field in ("forms","positions"):
            pair(cell[field],12)
            require(sum(cell[field]) == exact)
        a,b,c = cell["exact"],cell["cue_switch"],cell["cue_solved"]
        require(all(type(x) is int for x in (a,b,c)))
        require(0 <= a <= 6 and 4*a <= exact <= 18+a and 4*a <= c <= b <= 24)
        for field in ("forms","positions"):
            require(2*a <= min(cell[field]))
        # Cue pairs use exactly the two off-diagonal entries of each table.
        hits = sum(n*((k[1]=="0")+(k[2]=="1")) for k,n in cell["tables"].items())
        require(hits+b == 24+2*c)
        metrics = score.metrics(cell["tables"])
        yield f"def task{i} : Hist := {hist}"
        yield f"example : task{i}.sum = 24 ∧ task{i}[3]! = count panel {16 >> i} := by native_decide"
        yield f"example : margins task{i} = {metrics} := by native_decide"
        ones = sum(n*k.count("1" if i < 3 else "0") for k,n in cell["tables"].items())
        raw = f"ones task{i}" if i < 3 else f"96 - ones task{i}"
        yield f"example : {raw} = {ones} ∧ constants task{i} = {hist[0]+hist[15]} := by native_decide"
    copy = d["copy"]
    require(set(copy) == {"joint","hits","exact"})
    counts(copy["joint"],["00","01","10","11"],12)
    pair(copy["hits"],24)
    pair(copy["exact"],6)
    for j in range(2):
        solved = sum(n for k,n in copy["joint"].items() if k[j]=="1")
        require(2*solved <= copy["hits"][j] <= 12+solved)
        require(2*copy["exact"][j] <= solved <= 6+copy["exact"][j])
    yield "end Conditional.Release"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

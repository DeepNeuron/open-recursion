"""Check public count bounds and emit the corresponding Lean obligations."""
import json
from . import protocol as p, score


def require(condition):
    if not condition:
        raise ValueError("inconsistent public counts")


def decision(d):
    if not d["groups"]["supplied"]["perfect_roles"]:
        return "inconclusive"
    return "supports" if d["totals"]["qualified"] else "refutes"


def claims(d):
    require(set(d) == {"calls","tokens","groups","totals"})
    require(type(d["calls"]) is int and d["calls"] == p.CALLS)
    require(type(d["tokens"]) is int and p.CALLS <= d["tokens"] <= p.CALLS*2048)
    require(set(d["groups"]) == set(p.GROUPS) and set(d["totals"]) == set(score.TOTALS))
    for group in d["groups"].values():
        require(set(group) == set(score.FIELDS))
    require(all(type(x) is int and 0 <= x <= 48 for x in score.vector(d)))
    yield "namespace ProofReading"
    perfect = []
    for name, size in zip(p.GROUPS, p.SIZES, strict=True):
        v,y,c,f,b,s = [d["groups"][name][k] for k in score.FIELDS]
        n = 6*size
        require(v <= 2*n and c <= v and f <= y <= v-f and b <= f)
        require(s <= 6 and size*s <= b <= n-6+s)
        require(2*b <= c <= v-2*(f-b))
        require(v+2*b <= n+c+f and c+f <= n+2*b)
        if v == 2*n:
            require((y-f)%2 == 0)
        perfect.append(s)
        yield f"example : margins {size} {v} {y} {c} {f} {b} {s} = true := by decide"
    a,dels,full,q = [d["totals"][k] for k in score.TOTALS]
    for parts, count in [(perfect[:3],a), (perfect[4:6],dels),
                         ([a,dels,perfect[3]],full), ([full,perfect[6]],q)]:
        require(sum(parts)-6*(len(parts)-1) <= count <= min(parts))
        yield f"example : joint {parts} {count} = true := by decide"
    yield f"theorem outcome : decidePanel {perfect[6]} {q} = .{decision(d)} := by decide"
    yield "end ProofReading"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

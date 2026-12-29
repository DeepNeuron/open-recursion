"""Check necessary public constraints and emit Lean claims for the observed verdict."""
import json

from . import protocol as p, score


def require(ok):
    if not ok:
        raise ValueError("inconsistent release")


def vector(xs, n, limit):
    require(isinstance(xs,list) and len(xs) == n and
            all(type(x) is int and 0 <= x <= limit for x in xs))


def claims(d):
    require(set(d) == {"calls","tokens","parts","passes","structure","predictions","profiles"})
    require(type(d["calls"]) is int and d["calls"] == p.CALLS)
    require(type(d["tokens"]) is int and p.CALLS <= d["tokens"] <= p.CALLS*2048)
    require(set(d["parts"]) == set(p.PARTS))
    h = d["profiles"]
    stable, prefix, v, verdict = score.summary(h)
    require(isinstance(d["passes"],list) and len(d["passes"]) == 2)
    for row in d["passes"]:
        vector(row,5,6)
    for a,b,s in zip(*d["passes"],stable):
        require(a+b-6 <= s <= min(a,b))
    u,w = d["structure"], d["predictions"]
    vector([u,w],2,6)
    require(u+w-6 <= stable[4] <= min(u,w))
    yield "namespace Ladder"
    yield f"def observed : Counts := {[h[k] for k in score.MASKS]}"
    yield f"example : observed.sum = 6 ∧ alone observed = {stable} := by native_decide"
    yield f"example : throughStep observed = {prefix} ∧ violations observed = {v} := by native_decide"
    yield f"theorem decision : verdict observed = .{verdict} := by native_decide"
    both = sum(n for k,n in h.items() if k.endswith("11"))
    for num, den, expr in [(both,stable[3],"transferred observed"),
                           (prefix[4],prefix[3],"(throughStep observed)[4]!")]:
        base = "(alone observed)" if expr.startswith("transferred") else "(throughStep observed)"
        value = f"some ({num},{den})" if den else "none"
        yield f"example : rate ({expr}) {base}[3]! = {value} := by native_decide"
    for i, name in enumerate(p.PARTS):
        rows = d["parts"][name]
        require(isinstance(rows,list) and len(rows) == 2)
        pairs = p.SIZES[i]*3
        control = name.endswith("_control")
        for f,row in enumerate(rows):
            vector(row,3,2*pairs)
            hits,switches,wins = row
            require(wins <= pairs and switches <= pairs and 2*wins <= hits <= pairs+wins)
            correct_change = pairs-switches if control else switches
            require(hits + correct_change == pairs + 2*wins)
            require(d["passes"][f][p.STAGES[i]]*(pairs//6) <= wins)
            if i <= 2:
                require(wins - 6*(pairs//6-1) <= d["passes"][f][i])
            if i >= 5:
                require((u if i <= 6 else w)*(pairs//6) <= wins)
            yield (f"example : consistent {hits} {switches} {wins} {pairs} "
                   f"{str(control).lower()} = true := by native_decide")
    yield "end Ladder"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

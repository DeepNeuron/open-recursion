"""Necessary checks for the released counts. These cannot reconstruct responses."""
import json

from . import protocol as p, score


def require(ok):
    if not ok:
        raise ValueError("inconsistent aggregate")


def counts(xs, size, limit):
    require(type(xs) is list and len(xs) == size and
            all(type(x) is int and 0 <= x <= limit for x in xs))


def check_cell(c):
    require(set(c) == set(score.FIELDS))
    row = [c[k] for k in score.FIELDS]
    counts(row,14,48)
    cv,ch,cap,cp,v,h,cut,first,complete,perfect,qualified,valid,changes,solved = row
    require(2*cp <= ch <= cv <= 12-cap and ch <= 6+cp)
    require(h <= v <= 48-cut and first <= v)
    require(8*complete <= v <= 42+complete and 8*perfect <= h <= 42+perfect)
    require(perfect <= complete <= 6 and qualified <= min(cp,perfect))
    require(cp+perfect <= 6+qualified)
    require(2*perfect <= solved <= changes <= valid <= 12)
    require(2*complete <= valid and 2*valid <= v and 12-valid <= 48-v)
    require(2*solved <= h and 2*(changes-solved) <= v-h)
    require(changes <= min(first,v-first))
    # A balanced eight-item key requires four of each output for a perfect role.
    require(4*perfect <= min(first,v-first))
    require(h <= min(first,24)+min(v-first,24))
    return row


def claims(d):
    require(set(d) == {"calls","tokens","cells","contrasts","dual"})
    require(type(d["calls"]) is int and d["calls"] == p.CALLS)
    require(type(d["tokens"]) is int and p.CALLS <= d["tokens"] <= p.CALLS*2048)
    require(len(d["cells"]) == 16 and len(d["dual"]) == 8)
    cells = [check_cell(c) for c in d["cells"]]
    yield "namespace Apparatus.Release"
    yield f"def observed : List Cell := {cells}"
    for j,row in enumerate(d["dual"]):
        counts(row,3,6)
        require(row[2] <= min(row[0],row[1]) and row[0]+row[1] <= 6+row[2])
        for k,index in enumerate((3,9,10)):
            a,b = cells[2*j][index],cells[2*j+1][index]
            require(a+b-6 <= row[k] <= min(a,b))
        yield f"example : mapBound observed[{2*j}]! observed[{2*j+1}]! {row} = true := by native_decide"
    require(set(d["contrasts"]) == set(p.FACTORS))
    for name,bit in p.FACTORS.items():
        pair = d["contrasts"][name]
        require(len(pair) == 2)
        for g,m in enumerate(pair):
            n = (96,384)[g]
            counts(m,9,n)
            require(sum(m) == n)
            for side in (0,1):
                sub = [c for a,c in enumerate(cells) if bool(a & bit) == side]
                v = sum(c[4*g] for c in sub)
                h = sum(c[4*g+1] for c in sub)
                totals = [sum(m[i::3] if side else m[3*i:3*i+3]) for i in range(3)]
                require(totals == [n-v,v-h,h])
            tag = f"m{bit}_{g}"
            yield f"def {tag} : Matrix := ⟨{', '.join(map(str,m))}⟩"
            yield f"example : fits observed {bit} {str(g==0).lower()} {tag} = true := by native_decide"
            yield (f"example : net (right {tag}) (left {tag}) = "
                   f"({m[5]-m[7]} : Int) + ({m[2]-m[6]} : Int) := by native_decide")
            if bit == 4 and m[5]+m[7] == 0:
                yield (f"example : paired {tag} = {m[4]+m[8]} ∧ "
                       f"net (right {tag}) (left {tag}) = net {tag}.ir {tag}.ri := by "
                       f"exact noDisagreement {tag} (by native_decide)")
    n,gain,loss,out = score.decision(d["contrasts"]["placement"][1])
    yield f"example : paired m2_1 = {n} ∧ m2_1.wr = {gain} ∧ m2_1.rw = {loss} := by native_decide"
    yield f"theorem decision : verdict m2_1 = .{out} := by native_decide"
    yield "end Apparatus.Release"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

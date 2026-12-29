"""Check necessary constraints on the published margins and emit Lean obligations."""
import json
from . import protocol as p, score


def require(cond):
    if not cond:
        raise ValueError("inconsistent aggregate")


def counts(row, fields, limit):
    require(set(row) == set(fields))
    require(all(type(x) is int and 0 <= x <= limit for x in row.values()))
    return [row[k] for k in fields]


def check(name, *xs):
    return f"example : {name} {' '.join(map(str,xs))} = true := by decide"


def overlap(a, b, n, both):
    require(a+b-n <= both <= min(a,b))
    return check("bounds",a,b,n,both)


def switches(d, depth):
    cells = [d["arms"][a]["by_depth"][depth] for a in p.ARMS[3:]]
    if any(c["valid"] != 96 for c in cells):
        return None
    same = d["joint"][depth]["map_stable"]
    hits = sum(c["hits"] for c in cells)
    require(same <= hits and (hits-same)%2 == 0)
    right = (hits-same)//2
    require(right+same <= 192)
    return same,right,192-same-right


def claims(d):
    require(set(d) == {"calls","tokens","controls","arms","joint"})
    require(type(d["calls"]) is int and d["calls"] == p.CALLS)
    require(type(d["tokens"]) is int and p.CALLS <= d["tokens"] <= p.CALLS*2048)
    require(set(d["arms"]) == set(p.ARMS) and set(d["joint"]) == set(p.DEPTHS))
    v,h,b = counts(d["controls"],score.CONTROL,12)
    require(2*b <= h <= v and h <= 6+b)
    yield "namespace Lexical"
    for a in d["arms"].values():
        require(set(a) == set(score.CYCLE) | {"by_depth"})
        require(set(a["by_depth"]) == set(p.DEPTHS))
        ends,const,cycles,full = counts({k:a[k] for k in score.CYCLE}, score.CYCLE,96)
        cells = [a["by_depth"][k] for k in p.DEPTHS]
        for r in cells:
            v,y,h,t,s,b = counts(r,score.CELL,96)
            require(y <= v and h <= v and 0 <= b <= 24)
            # The target is balanced. On a fully valid table the number of
            # correct Yes replies equals (hits + Yes - 48) / 2.
            require(h <= min(y,48)+min(v-y,48) and v-h <= min(y,48)+min(v-y,48))
            if v == 96:
                require((h+y)%2 == 0)
            require(t+s <= h <= 72+b)
            for pairs in (t,s):
                require(2*b <= pairs <= 24+b and 2*pairs <= h <= 48+pairs)
            yield check("depthOK",v,y,h,t,s,b)
        x,y,z = [r["hits"] for r in cells]
        yield overlap(x,z,96,ends)
        yield overlap(ends,y,96,cycles)
        require(const+cycles <= 96 and const <= min(r["valid"] for r in cells))
        if all(r["valid"] == 96 for r in cells):
            require(ends-cycles <= const <= ends-cycles + (96-x-z+ends))
        t = [r["tables"] for r in cells]
        require(sum(t)-48 <= full <= min(t) and 4*full <= cycles <= 72+full)
    for depth in p.DEPTHS:
        a = [d["arms"][k]["by_depth"][depth] for k in p.ARMS]
        tables = [r["tables"] for r in a]
        ls,sg,ab,cd,all4,q,m,o,e = counts(d["joint"][depth],score.JOINT,192)
        for i,j,x in [(0,1,ls),(1,2,sg),(3,4,ab),(5,6,cd)]:
            yield overlap(tables[i],tables[j],24,x)
        yield overlap(ab,cd,24,all4)
        yield overlap(tables[0],all4,24,q)
        require(4*all4 <= e and 2*e <= o and m+2*e <= 192)
        if all(r["valid"] == 96 for r in a[3:]):
            # Each four-label pattern has an even number of unchanged edges.
            require((o+m)%2 == 0 and o <= m+2*e)
            same,right,wrong = switches(d,depth)
            require(4*(ab+cd) <= right <= 144+ab+cd)
            hits = sum(r["hits"] for r in a[3:])
            yield f"example : {right} = ({hits} - {same}) / 2 := uniqueSwitchCount {hits} {same} {right} (by decide)"
        yield check("changesOK",m,o,e,all4)
    baseline = d["arms"]["literal"]["by_depth"]["plain"]["tables"]
    passed = d["joint"]["plain"]["qualified"]
    yield f"theorem observed : verdict {baseline} {passed} = .{score.verdict(d)} := by decide"
    # A post-run implication, conditional on the published margins. Each
    # Square stores four valid labels and the first target in a checkerboard.
    for i,name in enumerate(p.ARMS[3:]):
        c = d["arms"][name]["by_depth"]["not"]
        if (c["valid"],c["hits"],c["terms"],c["states"]) != (96,48,0,0):
            continue
        require(c["yes"] % 4 == 0)
        yield f"""theorem constantArm{i} (xs : List Square)
    (n : xs.length = {c['valid']//4}) (hits : hitsTotal xs = {c['hits']})
    (pairs : pairTotal xs = {c['terms'] + c['states']}) (yes : yesTotal xs = {c['yes']}) :
    xs.all Square.constant = true ∧ xs.countP (fun s => s.a) = {c['yes']//4} := by
  have h := (saturation xs pairs).2 (by omega)
  have count := yesCount xs h
  exact ⟨h, by omega⟩"""
    yield "end Lexical"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

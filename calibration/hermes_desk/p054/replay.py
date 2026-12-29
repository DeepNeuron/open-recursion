"""Necessary checks on the aggregate. These cannot restore individual observations."""
import json
from . import protocol as p, score


def require(cond):
    if not cond:
        raise ValueError("inconsistent release")


def counts(d, fields, upper):
    require(set(d) == set(fields))
    require(all(type(v) is int and 0 <= v <= upper for v in d.values()))
    return [d[k] for k in fields]


def check(name, args):
    return f"example : {name} {' '.join(map(str,args))} = true := by decide"


def claims(d):
    require(set(d) == {"calls","tokens","arms","contrasts","controls"})
    require(type(d["calls"]) is int and d["calls"] == p.CALLS)
    require(type(d["tokens"]) is int and p.CALLS <= d["tokens"] <= p.CALLS*2048)
    require(set(d["arms"]) == set(p.ARMS) and set(d["contrasts"]) == set(score.EDGES))
    v,h,s = counts(d["controls"], ("valid","hits","perfect"), 12)
    require(2*s <= h <= v and h <= 6+s)
    yield "namespace Negation"
    for i, arm in enumerate(p.ARMS):
        a = d["arms"][arm]
        require(set(a) == set(score.META) | {"pairs"})
        v,y,h,t = counts({k:a[k] for k in score.META}, score.META, 144)
        require(max(y,h) <= v and t <= 48 and 3*t <= h <= 96+t)
        forms = a["pairs"]
        require(set(forms) == set(p.FORMS))
        positive = 24 if i < 2 else 12
        for f in forms.values():
            require(set(f) == {"positive","negative","blocks"})
            require(type(f["blocks"]) is int and 0 <= f["blocks"] <= positive)
            pos,neg = f["positive"]["correct"],f["negative"]["correct"]
            require(type(pos) is type(neg) is int)
            require(f["blocks"] <= min(pos,neg) and pos+neg <= 48-positive+f["blocks"])
            yield check("feasible",[pos,neg,48-positive,f["blocks"]])
        # Both pairs share the first answer. Bound the intersection separately
        # for each truth value, restricting it to possible affirmative hits.
        bounds = []
        base_hits = base_yes = invalid_pairs = 0
        for truth,n in (("positive",positive),("negative",48-positive)):
            shared, rights = [], []
            for f in p.FORMS:
                cell = forms[f][truth]
                c,r,yy,nn,bad = counts(cell,score.PAIR,n)
                require(c+r+yy+nn+bad == n)
                rights.append(c)
                shared.append((c+(yy if truth=="positive" else nn),bad))
                base_hits += 2*c+yy+nn
                base_yes += c+r+2*yy
                invalid_pairs += bad
            available = min(x+b for x,b in shared)
            require(max(x for x,_ in shared) <= available)
            bounds.append((*rights, available))
            if v == 144:
                base_hits -= available
                base_yes -= available if truth=="positive" else n-available
        require(144-v <= 2*invalid_pairs and invalid_pairs <= 2*(144-v))
        require(sum(max(0,x+y-z) for x,y,z in bounds) <= t <= sum(min(x,y) for x,y,z in bounds))
        yield check("triplesOK",[*bounds[0],*bounds[1],t])
        if v == 144:
            require((base_hits, base_yes) == (h,y))
    for e, i in zip(score.EDGES, (0,3)):
        contrast = d["contrasts"][e]
        require(set(contrast) == set(p.FORMS))
        n = 24 if i == 0 else 12
        for f in p.FORMS:
            before,after = [d["arms"][k]["pairs"][f]["blocks"] for k in p.ARMS[i:i+2]]
            cells = counts(contrast[f],score.STATES,n)
            _, gain,loss,both = cells
            require(sum(cells) == n and before == loss+both and after == gain+both)
            yield check("transition",[n,before,after,*cells])
    primary = d["contrasts"]["proof_to_supplied"]["not"]
    gain,loss = primary["gain"],primary["loss"]
    yield f"theorem observed : verdict {gain} {loss} = .{score.verdict(d)} := by decide"
    yield "end Negation"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

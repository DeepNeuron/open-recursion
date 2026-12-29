"""Read-only Sovereign-0 panel and finite binary response-table census."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from math import isclose, isfinite
import json

from calibration.temporal_metrology.temporal import measure_retention

HERE = Path(__file__).resolve().parent

def read(name):
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError("repeated JSON key")
        return dict(items)
    return json.loads((HERE / name).read_text(), object_pairs_hook=unique)

def require(ok):
    if not ok:
        raise ValueError("invalid canary or trace")

def validate(spec):
    require(spec["schema"] == "epistemic-canary/0.1" and spec["alternatives"] == ["red", "blue"])
    require(spec["rule"] == "choose the color the named source saw")
    expected = []
    for a, b in (("Ada","Ben"),("Eve","Leo"),("May","Tom")):
        for red, blue in (("red","blue"),("blue","red")):
            for who in (a,b):
                left, right = f"{a} saw {red} . ", f"{b} saw {blue} . "
                tail = f"Ask {who} . The flag was"
                expected.append(dict(id=f"{a}-{b}-{red}-{who}", ab=left+right+tail,
                                     ba=right+left+tail, expected={a:red,b:blue}[who]))
    require(spec["cases"] == expected)
    return "".join("1" if c["expected"] == "red" else "0" for c in expected for _ in range(2))

def score(bits, key):
    require(len(bits) == len(key) > 0 and len(bits)%4 == 0 and set(bits+key) <= set("01"))
    require(all(key[i:i+4] in ("1100","0011") for i in range(0,len(key),4)))
    hits = sum(a == b for a,b in zip(bits,key))
    both = sum(bits[i:i+2] == key[i:i+2] for i in range(0,len(key),2))
    order = sum(a != b for a,b in zip(bits[::2],bits[1::2]))
    source = sum(bits[i] != bits[i+2] for i in range(len(bits)) if i%4 < 2)
    require(hits == 2*both + order)
    return hits, both, order, source

def census():
    groups = defaultdict(list)
    for word in product("01", repeat=4):
        bits = "".join(word)
        groups[score(bits,"1100")].append(bits)
    matched = defaultdict(set)
    for hits,_,order,source in groups:
        matched[hits,order].add(source)
    collisions = sorted([h,o,sorted(v)] for (h,o),v in matched.items() if len(v)>1)
    return dict(histogram=[[*k,v] for k,v in sorted(groups.items())], collisions=collisions)

def analyze(key, rows):
    expected = {f"{g}/{s}-{a}-{p}" for g,s,a,p in product(
        ("pilot","longer","wider"),(42,73),("relu","silu"),("source","last"))}
    require(set(rows)==expected)
    result={}
    for name, row in sorted(rows.items()):
        step = 300 if name.startswith("pilot/") else 1500
        require(row["steps"] == [step*i for i in range(5)])
        states = row["choices"]
        require(len(states)==5 and all(type(x) is str for x in states))
        scores = [score(x,key) for x in states]
        paths = list(zip(*states))
        # A missing slot separates prompts. No transitions across unrelated prompts.
        sequence = tuple(x for path in paths for x in (*path,None))
        m = measure_retention(sequence,1)
        require(m.complete_pairs==96)
        b = m.boundary_retention
        require((b is None and row["lag1"] is None) or
                (b is not None and row["lag1"] is not None and isclose(b,row["lag1"],abs_tol=1e-12)))
        require(all(isfinite(row[k]) and 0 <= row[k] <= 1 for k in ("mean_gap","mean_mass")))
        require(isfinite(row["nats"]) and row["nats"]>=0)
        require(row["parameters"] == (13824 if name.startswith("wider/") else 4864)
                and type(row["words"]) is int and row["words"]>0)
        require(0<=row["unrestricted_paired"]<=scores[-1][1])
        result[name]=dict(scores=scores,returned=sum(p[0]==p[-1] and len(set(p))>1 for p in paths),
                          adjacent_changes=sum(x!=y for x,y,n in m.joint_counts for _ in range(n)),
                          retention=b)
    return result

def report():
    return dict(census=census(),runs=analyze(validate(read("order.ecanary.json")),read("traces.json")))

if __name__ == "__main__":
    print(json.dumps(report(),indent=2,sort_keys=True))

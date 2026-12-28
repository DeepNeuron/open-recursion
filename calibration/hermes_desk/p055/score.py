"""Match within a single role and object. Release no individual responses."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
CELL = ("valid","yes","hits","terms","states","tables")
CYCLE = ("ends","constant","cycles","complete")
# All entries below count tables, except the last three which count
# individual prompt comparisons across the two maps or definition orders.
JOINT = ("literal_familiar","familiar_glossed","maps_forward","maps_backward",
         "all_maps","qualified","map_stable","order_stable","equivariant")
CONTROL = ("valid","hits","perfect")


def empty(names):
    return dict.fromkeys(names,0)


def pool(rows):
    raw, tokens = {}, 0
    for (case, answer, n), expected in zip(rows, p.panel(), strict=True):
        if case != expected or case in raw or type(answer) is not int or answer not in range(3):
            raise ValueError("panel")
        if type(n) is not int or not 1 <= n <= 2048:
            raise ValueError("usage")
        raw[case] = answer
        tokens += n

    arms = {a: dict(by_depth={f: empty(CELL) for f in p.DEPTHS}, **empty(CYCLE))
            for a in p.ARMS}
    joint = {f: empty(JOINT) for f in p.DEPTHS}
    controls = empty(CONTROL)
    words = []
    for seat in range(6):
        word = []
        for obj in range(4):
            answers, passes = {}, {}
            for a,name in enumerate(p.ARMS):
                group = arms[name]
                hits = []
                for depth,form in enumerate(p.DEPTHS):
                    cases = [p.Case(seat,a,obj,k//2,k%2,depth) for k in range(4)]
                    row = [raw[c] for c in cases]
                    answers[a,depth] = row
                    word.extend(row)
                    ok = [x == p.gold(c) for x,c in zip(row,cases)]
                    hits.append(ok)
                    passes[a,depth] = all(ok)
                    cell = group["by_depth"][form]
                    cell["valid"] += sum(x < 2 for x in row)
                    cell["yes"] += row.count(1)
                    cell["hits"] += sum(ok)
                    cell["terms"] += all(ok[:2]) + all(ok[2:])
                    cell["states"] += all(ok[::2]) + all(ok[1::2])
                    cell["tables"] += all(ok)
                for k in range(4):
                    x,y,z = (answers[a,d][k] for d in range(3))
                    group["constant"] += x == y == z < 2
                    group["ends"] += hits[0][k] and hits[2][k]
                    group["cycles"] += all(h[k] for h in hits)
                group["complete"] += all(map(all,hits))
            for d,form in enumerate(p.DEPTHS):
                j = joint[form]
                ok = [passes[a,d] for a in range(7)]
                j["literal_familiar"] += ok[0] and ok[1]
                j["familiar_glossed"] += ok[1] and ok[2]
                j["maps_forward"] += ok[3] and ok[4]
                j["maps_backward"] += ok[5] and ok[6]
                j["all_maps"] += all(ok[3:])
                j["qualified"] += ok[0] and all(ok[3:])
                for k in range(4):
                    x,y,z,w = (answers[a,d][k] for a in range(3,7))
                    j["map_stable"] += (x == y < 2) + (z == w < 2)
                    j["order_stable"] += (x == z < 2) + (y == w < 2)
                    j["equivariant"] += x == z and y == w and x+y == 1
        copy = [raw[p.Case(seat,7,0,i,0,0)] for i in range(2)]
        controls["valid"] += sum(x < 2 for x in copy)
        controls["hits"] += (copy[0]==1) + (copy[1]==0)
        controls["perfect"] += copy == [1,0]
        words.append("".join(map(str,word+copy)))
    return dict(calls=len(raw),tokens=tokens,arms=arms,joint=joint,controls=controls),words


def vector(d):
    out = []
    for name in p.ARMS:
        a = d["arms"][name]
        out.extend(a["by_depth"][f][k] for f in p.DEPTHS for k in CELL)
        out.extend(a[k] for k in CYCLE)
    out.extend(d["joint"][f][k] for f in p.DEPTHS for k in JOINT)
    return out + [d["controls"][k] for k in CONTROL]


def verdict(d):
    if d["arms"]["literal"]["by_depth"]["plain"]["tables"] == 0:
        return "inconclusive"
    return "supports" if d["joint"]["plain"]["qualified"] else "refutes"


def release(rows):
    d,words = pool(rows)
    src = (HERE/"Lexical.lean").read_text()
    src += f'\nexample : Lexical.audit "{" ".join(words)}" = {vector(d)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Private.lean"
        path.write_text(src)
        subprocess.run(["lean","-j1","-DwarningAsError=true",str(path)],check=True,
                       timeout=180,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return d

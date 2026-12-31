"""Separate command scheduling and native collection from the observer."""
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
STARTS = [(6,7), (7,6), (11,17), (23,13), (31,31), (127,193)]
SETTINGS = list(product((32,64), (-60,0,60)))
SEEDS = [(19,9,"A"), (19,9,"B"), (9,19,"B"), (9,19,"C")]


def words(x, y):
    n = max(x, y)+2
    return ["A"*(x+2)+"C"*(y+2), "C"*(y+2)+"A"*(x+2),
            "B"*n, "ACB"*n, "A"*x+"B"*(y+2), "C"*y+"B"*(x+2), "ABCACB"*100]


def schedule():
    return [(w,e,x,y,s) for w,e in SETTINGS for x,y in STARTS for s in words(x,y)]


def canonical(value):
    return json.dumps(value, sort_keys=True, indent=2)+"\n"


def save(path, value):
    with path.open("x") as f:
        f.write(canonical(value))


def observe(folder, stage, queries):
    path = folder/(stage+".txt")
    with tempfile.TemporaryDirectory() as tmp:
        meter = Path(tmp)/"meter"
        subprocess.run(["gcc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                        "-fno-fast-math", "-frounding-math", str(HERE/"meter.c"),
                        "-lm", "-o", str(meter)], check=True)
        with path.open("xb") as log:
            subprocess.run([str(meter)], input=("\n".join(queries)+"\n").encode(),
                           stdout=log, check=True)
    for query, line in zip(queries, path.read_text().splitlines(), strict=True):
        if not line.startswith(query+" "):
            raise ValueError("reading order")
        yield line[len(query)+1:].split()


def seed(folder):
    folder.mkdir()
    # I is a reset-only sensor request. Its placeholder command is never issued.
    queries = [f"S 64 0 {x} {y} {c*5}" for x,y,c in SEEDS]
    queries.extend(f"I 64 0 {x} {y} A" for x,y in STARTS)
    rows = list(observe(folder, "seed", queries))
    data = {"left": [], "right": [], "initial": []}
    for i, row in enumerate(rows):
        if i >= len(SEEDS):
            u,v = row
            data["initial"].append([int(u),int(v)])
            continue
        if len(row) != 17:
            raise ValueError("malformed seed")
        for j in range(0,15,3):
            u,v,bit,r,s = map(int,row[j:j+5])
            data["left" if i < 2 else "right"].append([SEEDS[i][2],u,v,r,s,bit])
    save(folder/"seed.json",data)


def transfer(folder):
    if (folder/"seed.json").read_bytes() != (HERE/"seed.json").read_bytes():
        raise ValueError("different calibration")
    from forecast import freeze
    data = json.loads((HERE/"seed.json").read_bytes())
    if canonical(freeze(data)) != (HERE/"forecast.json").read_text():
        raise ValueError("different forecast")
    panel = schedule()
    queries = [f"T {w} {e} {x} {y} {s}" for w,e,x,y,s in panel]
    results = []
    for (_,_,x,y,word), row in zip(panel,observe(folder,"transfer",queries),strict=True):
        u,v,bits = row
        if [int(u),int(v)] != data["initial"][STARTS.index((x,y))]:
            raise ValueError("initial sensor mismatch")
        if len(word) != len(bits) or set(bits)-set("01"):
            raise ValueError("invalid trace")
        results.append(bits)
    save(folder/"observed.json",results)


if __name__ == "__main__":
    {"seed":seed,"transfer":transfer}[sys.argv[1]](Path(sys.argv[2]).resolve())

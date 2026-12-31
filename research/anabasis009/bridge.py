"""Optional retrospective substitution into the public ANABASIS-008 instrument."""
from hashlib import sha256
import json
from pathlib import Path
import sys

if __package__:
    from .transfer import count, frozen
else:
    from transfer import count, frozen

PINS = {
    "seed": "4d3ed59d13e530988491c6b7b216486e3580f982d97d9e501e19c59863592f80",
    "observed": "945f7ecd09c95962ad788efe926cb411410b415bf22073a6e8884d862a2fac1d",
}
STARTS = [(6, 7), (7, 6), (11, 17), (23, 13), (31, 31), (127, 193)]


def load(folder, name):
    raw = (folder / (name + ".json")).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("unexpected 008 archive: " + name)
    return json.loads(raw)


def predict(x, y, word):
    for cmd in word:
        a, b = x, y
        if cmd != "C" and x:
            x -= 1
        if cmd != "A" and y:
            y -= 1
        yield "1" if (x, y) != (a, b) else "0"


def schedule(x, y):
    k = max(x, y)+2
    return ("A"*(x+2)+"C"*(y+2), "C"*(y+2)+"A"*(x+2),
            "B"*k, "ACB"*k, "A"*x+"B"*(y+2), "C"*y+"B"*(x+2), "ABCACB"*100)


def reuse(folder):
    points = load(folder, "seed")["initial"]
    actual = load(folder, "observed")
    results = []
    for graph in frozen()["solutions"]["grid"]["graphs"]:
        decoded = []
        for u, v in points:
            total = v - count(graph, u, u)
            decoded.append((total+total+total-u, u-total-total))
        rows = ["".join(predict(*z, word)) for start, z in zip(STARTS, decoded, strict=True)
                for word in schedule(*start)] * 6
        misses = sum(a != b for r, s in zip(rows, actual, strict=True)
                     for a, b in zip(r, s, strict=True))
        results.append(dict(starts_correct=decoded == STARTS, misses=misses))
    return dict(traces=len(actual), bits=sum(map(len, actual)), results=results)


if __name__ == "__main__":
    print(json.dumps(reuse(Path(sys.argv[1])), indent=2, sort_keys=True))

"""Score the committed controllers using remaining lengths, outside the solver."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = "053be3e7c36101b3e067adc90566b43a1b09ef8d96fe20e1c31fc890f5ac69eb"


def frozen():
    raw = (HERE / "frozen.json").read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("changed calibration archive")
    return json.loads(raw)


def count(graph, x, y):
    """Second interpreter. Exhausting the finite configuration bound means a loop."""
    pc, a, b, ticks = 1, x, y, 0
    for _ in range(len(graph) * (x + 1) * (y + 1)):
        row = graph[pc-1]
        match row:
            case ["L", yes, no]:
                pc = yes if a else no
                a = max(0, a-1)
            case ["R", yes, no]:
                pc = yes if b else no
                b = max(0, b-1)
            case ["l", nxt]:
                a, pc = x, nxt
            case ["r", nxt]:
                b, pc = y, nxt
            case ["P", nxt]:
                ticks, pc = ticks + 1, nxt
            case _:
                raise ValueError(row)
        if not pc:
            return ticks
    return None


def panel():
    return [(x, y) for x in range(33) for y in range(33) if max(x, y) > 4] + [
        (1, 257), (257, 1), (71, 113), (113, 71)]


def score():
    worlds = frozen()["solutions"]
    cases = panel()
    results = {}
    for name, solution in worlds.items():
        errors = []
        for graph in solution["graphs"]:
            bad = []
            for i, (x, y) in enumerate(cases):
                desired = {"chain": x+y, "grid": x*y, "zip": min(x, y),
                           "twin": x*y + int(min(x, y) > 4)}[name]
                if count(graph, x, y) != desired:
                    bad.append(i)
            # A compact, exact archive of miss positions in schedule order.
            errors.append({"misses": len(bad), "mask_hex": format(sum(1 << i for i in bad), "x")})
        results[name] = errors
    return {"cases": len(cases), "results": results}


if __name__ == "__main__":
    print(json.dumps(score(), sort_keys=True, indent=2))

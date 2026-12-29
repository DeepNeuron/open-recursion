"""Generate public Lean checks from the frozen panel and released margins."""
import json
from itertools import product

from . import protocol as p, score


def shape(data, fields):
    if type(data) is not dict or set(data) != set(fields):
        raise ValueError("unexpected fields")


def cell(data, fields):
    shape(data, fields)
    if any(type(n) is not int or not 0 <= n <= 96 for n in data.values()):
        raise ValueError("invalid margin")
    return "⟨" + ", ".join(str(data[k]) for k in fields) + "⟩"


def manifest():
    for seat, key, bank, via in product(range(6), p.ANSWERS, range(3), range(2)):
        c = p.Case(seat, *map(int, key), bank, via)
        def pins(t):
            value = p.force(c, t)
            return "".join(map(str, (value*2)[:2]))
        yield key + str(via) + pins(False) + pins(True) + str(c.q ^ int(bank == 2)) + p.solve(c)


def replay(report):
    shape(report, ("calls", "tokens", "banks", "joint"))
    if (type(report["calls"]) is not int or report["calls"] != 288
            or type(report["tokens"]) is not int or not 288 <= report["tokens"] <= 288*2048):
        raise ValueError("usage")
    shape(report["banks"], p.BANKS)
    yield "namespace Published"
    yield f"example : manifest = {json.dumps(list(manifest()))} := by native_decide"
    for name in p.BANKS:
        yield f"def {name}Cell : Cell := " + cell(report["banks"][name], score.FIELDS)
        yield f"example : valid {name}Cell = true := by decide"
    cells = list(report["banks"].values())
    wins = sum((c["cause"] + c["cause_changed"] - 48)//2 for c in cells)
    losses = sum(c["cause_changed"] for c in cells) - wins
    yield (f"example : rightBoth circuitCell + rightBoth waterCell + "
           f"rightBoth archiveCell = {wins} := by decide")
    yield (f"example : circuitCell.changed + waterCell.changed + archiveCell.changed "
           f"= {wins} + {losses} := by decide")
    j = report["joint"]
    yield "def result : Joint := " + cell(j, score.JOINT)
    yield "example : pooled result circuitCell waterCell archiveCell = true := by decide"
    outcome = min(j["cf_informative"], j["test_informative"]) > 12
    yield f"theorem observed : passes result = {str(outcome).lower()} := by decide"
    yield "end Published"


if __name__ == "__main__":
    print("\n".join(replay(json.loads((score.HERE/"pooled.json").read_text()))))

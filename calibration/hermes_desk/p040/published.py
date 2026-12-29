"""Validate the fixed pooled schema, de-duplicate the first pass and emit Lean data."""
import json
from pathlib import Path
from math import isfinite

from .pool import ARMS, KINDS, counts

HERE = Path(__file__).resolve().parent
KEYS = {"paths", "met_by_pass", "suffix_start", "censored", "lost_after_second",
        "final_abstain", "final_conflict", "median_ms", "tokens"}


def validate(panel):
    if set(panel) != {"calls", "conditions"} or type(panel["calls"]) is not int:
        raise ValueError("Panel fields")
    cells = panel["conditions"]
    if set(cells) != {k + "/" + arm for k in KINDS for arm in ARMS}:
        raise ValueError("Unexpected breakdown")
    for kind, n in KINDS.items():
        pair = [cells[kind + "/" + a] for a in ARMS]
        for cell in pair:
            if set(cell) != KEYS or cell["paths"] != n:
                raise ValueError("Unexpected cell")
            columns = ("met_by_pass", "suffix_start", "median_ms", "tokens")
            if not all(type(cell[c]) is list and len(cell[c]) == 3 for c in columns):
                raise ValueError("Missing pass")
            if not all(type(x) is int and 0 <= x <= n for x in counts(cell)):
                raise ValueError("Invalid counts")
            if not all(type(x) is int and x > 0 for x in cell["tokens"]):
                raise ValueError("Invalid usage")
            if not all(type(x) in (float, int) and isfinite(x) and x >= 0 and (2*x) % 1 == 0
                       for x in cell["median_ms"]):
                raise ValueError("Invalid time")
            a,b,c = cell["met_by_pass"]
            x,y,z = cell["suffix_start"]
            abstain, conflict = cell["final_abstain"], cell["final_conflict"]
            if (x > a or y > n-a or c != x+y+z or c + cell["censored"] != n
                    or x+y+cell["lost_after_second"] != b or b+z > n):
                raise ValueError("Inconsistent revision totals")
            if kind in ("open", "inconsistent"):
                if abstain != c or abstain+conflict > n or (kind == "inconsistent" and c+conflict != n):
                    raise ValueError("Inconsistent uncertainty totals")
            elif c + abstain + conflict != n:
                raise ValueError("Inconsistent mapping totals")
        if any(pair[0][key][0] != pair[1][key][0] for key in ("met_by_pass", "tokens", "median_ms")):
            raise ValueError("Unshared first pass")
    if panel["calls"] != 5 * sum(KINDS.values()):
        raise ValueError("Invalid budget")
    return cells


def totals(cells):
    primary = [sum(cells[k+"/"+arm]["met_by_pass"][2] for k in ("swap", "cycle"))
               for arm in ARMS]
    tokens = sum(sum(r["tokens"][int(name.endswith("/list")):]) for name,r in cells.items())
    return (*primary, tokens)


def emit():
    panel = json.loads((HERE / "pooled.json").read_text())
    cells = validate(panel)
    print("import Std\nnamespace Published")
    print("def data : List (List Nat) := [")
    print(",\n".join(str(counts(cells[k+"/"+a]) + cells[k+"/"+a]["tokens"])
                      for k in KINDS for a in ARMS))
    print("]\nend Published")


if __name__ == "__main__":
    emit()

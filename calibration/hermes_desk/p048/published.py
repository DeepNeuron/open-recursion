"""Validate the public schema and generate Lean propositions from named fields."""
import json
from pathlib import Path

from . import protocol as p, score as s


def check_shape(data, template):
    if isinstance(template, dict):
        if type(data) is not dict or data.keys() != template.keys():
            raise ValueError("unexpected fields")
        for name, item in template.items():
            check_shape(data[name], item)
    elif type(data) is not int or data < 0:
        raise ValueError("invalid count")


def propositions(data):
    check_shape(data, dict(graphs=0, calls=0, tokens=0,
                           banks={str(d): s.counts() for d in p.BANKS}))
    if (data["graphs"] != p.GRAPHS or data["calls"] != p.CALLS
            or not p.CALLS <= data["tokens"] <= 2048 * p.CALLS):
        raise ValueError("invalid totals")
    yield "open Published"
    for depth in p.BANKS:
        name = f"depth{depth}"
        bank = data["banks"][str(depth)]
        groups = ["⟨" + ", ".join(str(bank[k][f]) for f in fields) + "⟩"
                  for k, fields in s.counts().items()]
        yield f"def {name} : Bank := ⟨" + ", ".join(groups) + "⟩"
        yield f"theorem consistent{depth} : {name}.ok = true := by decide"
    yield ("theorem observed : decision depth2.unbuilt depth4.unbuilt = ."
           + s.verdict(data) + " := by decide")


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("pooled.json").read_text())
    print(*propositions(data), sep="\n")

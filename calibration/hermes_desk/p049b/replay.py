"""Render only validated integer fields as closed Lean propositions."""
import json
from . import protocol as p, score as s


def natural(value):
    if type(value) is not int or value < 0:
        raise ValueError("invalid count")
    return str(value)


def record(cell, keys):
    if set(cell) != set(keys):
        raise ValueError("invalid margin keys")
    return "⟨" + ", ".join(natural(cell[k]) for k in keys) + "⟩"


def claims(report):
    if (set(report) != {"calls", "tokens", "arms", "traces"}
            or natural(report["calls"]) != str(p.CALLS)
            or not p.CALLS <= int(natural(report["tokens"])) <= 2048 * p.CALLS
            or set(report["arms"]) != set(p.ARMS)
            or set(report["traces"]) != {"1", "2", "4"}):
        raise ValueError("incomplete pool")
    yield "open Release"
    for name in p.ARMS:
        a = report["arms"][name]
        if set(a) != {"labels", "1", "2", "4", "recovered"}:
            raise ValueError("invalid arm")
        fields = [natural(a["labels"])]
        fields.extend(record(a[str(d)], s.FIELDS) for d in p.DEPTHS)
        fields.append(natural(a["recovered"]))
        yield f"def report_{name} : Arm := ⟨" + ", ".join(fields) + "⟩"
        yield f"example : report_{name}.ok report_original.two.perfect = true := by decide"
    yield "example : report_original.recovered = 0 := by decide"
    for d in p.DEPTHS:
        yield f"def trace_{d} : Release.Trace := " + record(report["traces"][str(d)], s.TRACE)
        yield f"example : trace_{d}.ok = true := by decide"
    yield "example : trace_1.valid = trace_1.endpoint := by decide"
    value = "true" if s.verdict(report) == "supports" else "false"
    yield f"theorem observed : support report_reverse report_direct = {value} := by decide"


if __name__ == "__main__":
    print(*claims(json.loads((s.HERE/"pooled.json").read_text())), sep="\n")

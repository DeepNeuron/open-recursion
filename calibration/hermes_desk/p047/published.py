"""Generate public Lean checks using only the design and aggregate report."""
import json

from . import protocol as p, score


def named(obj, names):
    if type(obj) is not dict or set(obj) != set(names):
        raise ValueError("unexpected fields")


def num(x):
    if type(x) is not int or not 0 <= x <= 2048*p.CALLS:
        raise ValueError("invalid count")
    return x


def claims(report):
    named(report, ("pairs", "calls", "tokens", "cards", "reset_drift", "arms", "coached_vs"))
    if (num(report["pairs"]) != 108 or num(report["calls"]) != 1524
            or num(report["tokens"]) < 1524 or num(report["reset_drift"]) > 216):
        raise ValueError("unexpected size")
    named(report["arms"], p.ARMS)
    cards = report["cards"]
    named(cards, ("before", "after", "corrected", "broken"))
    x, y, u, v = (num(cards[k]) for k in ("before", "after", "corrected", "broken"))
    if not (x+u == y+v <= 6 and u <= y and v <= x):
        raise ValueError("impossible transitions")
    blocks = [[f"{j}{c.before}{c.immediate}{c.later}" for c in p.panel(seat) if c.bank == bank]
              for seat in p.order() for j, bank in enumerate(p.BANKS)]
    yield "namespace Published"
    yield f"example : panelOK {json.dumps(blocks)} = true := by native_decide"
    totals = {}
    for arm in p.ARMS:
        counts = report["arms"][arm]
        named(counts, p.BANKS)
        cells = []
        for bank in p.BANKS:
            named(counts[bank], score.FIELDS)
            cells.append("⟨"+", ".join(str(num(counts[bank][k])) for k in score.FIELDS)+"⟩")
        totals[arm] = sum(c["both"] for c in counts.values())
        yield f"def a_{arm} : Arm := ⟨{', '.join(cells)}⟩"
    for arm in p.ARMS:
        yield f"example : validArm a_{arm} a_reset = true := by decide"
    for bank in p.BANKS:
        reset = report["arms"]["reset"][bank]
        if reset["lost"] or reset["gained"]:
            raise ValueError("self-contrast")
    names = ("self", "neutral", "cold", "reference", "swapped")
    named(report["coached_vs"], names)
    for name in names:
        d = report["coached_vs"][name]
        named(d, ("gain", "loss", "changed"))
        args = " ".join(str(num(d[k])) for k in ("gain", "loss", "changed"))
        yield f"example : comparison a_coached a_{name} {args} = true := by decide"
    supported = (all(totals["coached"] > totals[k] for k in ("reset", "self", "neutral"))
                 and all(report["arms"]["coached"][b]["both"] >
                         report["arms"]["reset"][b]["both"] for b in p.BANKS))
    result = "true" if supported else "false"
    yield "theorem observed : passes a_coached a_reset a_self a_neutral = "+result+" := by decide"
    yield "end Published"


if __name__ == "__main__":
    print("\n".join(claims(json.loads((score.HERE/"pooled.json").read_text()))))

"""Validate the frozen panel and rescore private pairs in Lean before release."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).resolve().parent
FIELDS = ("family", "exact", "both", "executed", "gained", "lost", "expanded")


def validate(row, expected):
    c, choices, forecasts = row.case, row.choices, row.forecasts
    if c != expected or len(choices) != 3 or any(x not in p.CHOICES for x in choices):
        raise ValueError("Panel mismatch")
    gold = p.target(c)
    required = set((*choices, gold)) & set(p.RULES) if gold in p.RULES else set()
    if set(forecasts) != required or any(len(s) != 8 or set(s)-set("01")
                                         for s in forecasts.values()):
        raise ValueError("Invalid predictions")
    if (row.calls != 3+len(required) or type(row.tokens) is not int
            or not row.calls <= row.tokens <= row.calls*2048):
        raise ValueError("Call accounting")


def encode(row):
    c, chosen = row.case, row.choices
    gold = p.target(c)
    codes = "".join(str(p.CHOICES.index(k)) for k in (c.incumbent, gold, *chosen))
    goal = p.output(c.probes, gold) if gold in p.RULES else "-"*8
    return codes + goal + "".join(row.forecasts.get(k, "-"*8) for k in (gold, *chosen))


def pool(rows, calls):
    if len(rows) != 216 or calls != sum(r.calls for r in rows):
        raise ValueError("Incomplete panel")
    reference = dict.fromkeys(p.KINDS, 0)
    arms = {a: {k: dict.fromkeys(FIELDS, 0) for k in p.KINDS} for a in p.ARMS}
    for r, expected in zip(rows, p.cases(), strict=True):
        validate(r, expected)
    for left, right in zip(rows[::2], rows[1::2], strict=True):
        if p.mirror(left.case) != right.case:
            raise ValueError("Unpaired inputs")
        for r in (left, right):
            c = r.case
            gold = p.target(c)
            category = p.kind(c, gold)
            unique = gold in p.RULES
            predicts = unique and r.forecasts[gold] == p.output(c.probes, gold)
            reference[category] += int(predicts)
            raw = r.choices[0] == gold
            for arm, k in zip(p.ARMS, r.choices, strict=True):
                cell = arms[arm][category]
                same = p.kind(c, k) == category
                exact = k == gold
                if unique and k in p.RULES:
                    # All eight programs differ on the sealed complement.
                    if exact != (p.output(c.probes, k) == p.output(c.probes, gold)):
                        raise ValueError("Indistinct test programs")
                for field, flag in zip(FIELDS, (same, exact, False, exact and predicts,
                                               exact and not raw, raw and not exact,
                                               p.kind(c, k) == "expand"), strict=True):
                    cell[field] += int(flag)
        for i, arm in enumerate(p.ARMS):
            if all(r.choices[i] == p.target(r.case) for r in (left, right)):
                arms[arm][category]["both"] += 1
    return dict(cases=216, calls=calls, tokens=sum(r.tokens for r in rows),
                arms=arms, reference=reference)


def release(rows, calls):
    report = pool(rows, calls)
    words = " ".join(sorted(encode(a)+encode(b) for a, b in zip(rows[::2], rows[1::2], strict=True)))
    counts = [cell[k] for group in report["arms"].values() for cell in group.values()
              for k in FIELDS] + list(report["reference"].values())
    proof = (HERE/"Rupture.lean").read_text()
    proof += f'\nexample : Rupture.audit "{words}" = {counts} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Rescore.lean"
        path.write_text(proof)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=360)
    return report

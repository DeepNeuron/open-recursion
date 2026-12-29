"""All scores are exact per-case credit means. No access to individual row IDs."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from direct import gross
from freeze import BALANCED, DEPTHS, snapshot
from reveal import TRIPLES, future, inside
from valence import attacks, panel

HERE = Path(__file__).resolve().parent
KINDS = ("act", "diagnose")
MASKS = tuple(range(1, 256, 2))  # 255 is the no-bit code


def counts(m, kind, t):
    margin = [2*(c & t).bit_count() - c.bit_count() for c in (m, m ^ 255)]
    return 2*sum(max(0, v) if kind == "act" else abs(v) for v in margin)


def lookup():
    table = {}
    for m, k, t in product(MASKS, KINDS, TRIPLES):
        v = gross(m, k, t)
        if v != counts(m, k, t):
            raise ValueError((m, k, t, v))
        table[m, k, t] = v - int(m != 255)
    return table


def load():
    draw = json.loads((HERE / "draw.json").read_text())
    rows = (HERE / "frozen.json").read_bytes()
    if rows != snapshot().encode() or sha256(rows).hexdigest() != draw["frozen_sha256"]:
        raise ValueError("map mismatch")
    return json.loads(rows), list(future(draw["seed"]))


def mean(values):
    values = list(values)
    return F(sum(values), len(values))


def report():
    rows, tasks = load()
    table = lookup()
    blind = {(k, t): mean(table[m, k, t] for m in BALANCED)
             for k, t in product(KINDS, TRIPLES)}
    # Paired comparisons on the realized panel. Transpose by one structure
    # at fixed repeat. This is deliberately a mismatch, not independent noise.
    by_arm = {}
    for i, (row, (k, t)) in enumerate(zip(rows, tasks, strict=True)):
        z = BALANCED[i // 8]
        arms = {f"past{d}": m for d, m in zip(DEPTHS, row, strict=True)}
        arms.update(none=255, latent=z, transpose=rows[(i+8) % len(rows)][-1],
                    hindsight=t if t & 1 else 255 ^ t)
        values = {a: table[m, k, t] for a, m in arms.items()}
        values["uniform"] = blind[k, t]
        for a, v in values.items():
            by_arm.setdefault(a, []).append((k, v, v-values["none"], v-values["uniform"]))

    def summary(records, kind):
        sample = [r for r in records if kind == "all" or r[0] == kind]
        if not sample:
            return None
        return {name: mean(r[j] for r in sample)
                for j, name in enumerate(("net", "vs_none", "vs_uniform"), 1)}

    realized = {arm: {k: summary(r, k) for k in (*KINDS, "all")}
                for arm, r in by_arm.items()}
    # Exact sensitivity at the same frozen maps for each prefix.
    exact = {}
    for j, depth in enumerate(DEPTHS):
        masks = [row[j] for row in rows]
        truth = [BALANCED[i // 8] for i in range(len(rows))]
        stats = {"recovered": sum(m == z for m, z in zip(masks, truth, strict=True))}
        for panel_name, selection in (("within", True), ("cross", False), ("null", None)):
            pairs = [(m, t) for m, z in zip(masks, truth, strict=True)
                     for t in TRIPLES if selection is None or inside(t, z) == selection]
            stats[panel_name] = {k: mean(table[m, k, t] for m, t in pairs) for k in KINDS}
            stats[panel_name]["vs_uniform"] = mean(
                table[m, k, t] - blind[k, t] for m, t in pairs for k in KINDS)
        exact[depth] = stats
    controls = {}
    for size in range(5):
        masks = [m for m in MASKS if min(m.bit_count(), 8-m.bit_count()) == size]
        controls[size] = dict(count=len(masks), **{
            k: mean(table[m, k, t] for m in masks for t in TRIPLES) for k in KINDS})
    full = realized["past28"]["all"]
    transfer = (full["vs_none"] > 1 and full["vs_uniform"] > 1 and
                exact[28]["cross"]["vs_uniform"] < 0)
    val = panel()
    attacks()
    neutral = any(r["value"] == 0 and r["observed"] == "unresolved"
                  for r in val["live_witnesses"])
    return dict(instruments=Counter(k for k, t in tasks),
                within=sum(inside(t, BALANCED[i//8]) for i, (k, t) in enumerate(tasks)),
                comparisons=len(table), realized=realized, exact=exact, blind=controls,
                valence=val, verdicts=dict(transfer=transfer, neutral_witness=neutral))


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, default=str))

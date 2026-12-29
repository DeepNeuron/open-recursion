"""Exact regret via cell counts. Utilities are integer totals over 32 worlds."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from freeze import snapshot
from reveal import calibration

HERE = Path(__file__).resolve().parent
ARMS = ("full", "present", "option", "dormant", "ab_control")
N = 32


def evidence():
    data = (HERE / "frozen.json").read_bytes()
    draw = json.loads((HERE / "draw.json").read_text())
    if data != snapshot().encode() or sha256(data).hexdigest() != draw["frozen_sha256"]:
        raise ValueError("frozen memory mismatch")
    if calibration(draw["rank"]) != draw["f"]:
        raise ValueError("calibration mismatch")
    rows = json.loads(data)
    for h, row in enumerate(rows):
        row["ab_control"] = [f"{h:04b}"[:2], ""]
    return rows, draw


def partition(rows, arm):
    cells = {}
    a, b = map(len, rows[0][arm])
    for h, row in enumerate(rows):
        hot, cold = row[arm]
        if (len(hot), len(cold)) != (a, b) or a + b > 4 or int(hot[0]) != h // 8:
            raise ValueError("storage or route mismatch")
        if b and hot + cold != f"{h:04b}":
            raise ValueError("archive cannot reconstruct")
        cells.setdefault(hot, []).append(h)
    return cells, 3*a + b, bool(b)


def score(part, f, price=5, timely=True):
    cells, storage, archive = part
    missed = reads = 0
    for histories in cells.values():
        n = len(histories)
        ones = sum(f[h] == "1" for h in histories)
        # Two possible readings per history. Wrong repair costs 32 vs oracle.
        loss = 32 * min(ones, n-ones)
        if archive and timely and storage + price <= 12 and loss > price*n:
            reads += 2*n
        else:
            missed += 2*loss
    return dict(old_regret=0, old_net=-N*storage, regret=missed, reads=reads,
                net=N*(16-storage) - missed - price*reads)


def verdict(t):
    full, present, option, dormant = (t[a] for a in ARMS[:4])
    return dict(primary=all(t[a]["old_regret"] == 0 for a in ARMS[:4])
                and present["regret"] > 0
                and dormant["net"] > max(full["net"], present["net"]),
                option=option["net"] > present["net"])


def balanced():
    for subset in combinations(range(16), 8):
        yield "".join(str(int(h in subset)) for h in range(16))


def report():
    from direct import evaluate

    rows, draw = evidence()
    parts = {a: partition(rows, a) for a in ARMS}
    old = {a: evaluate(rows, a) for a in ARMS}
    law = draw["f"]
    actual = {a: score(parts[a], law) for a in ARMS}
    hist = {a: Counter() for a in ARMS}
    counts, paired = Counter(), Counter()
    mismatches = []
    for rank, f in enumerate(balanced()):
        if rank == draw["rank"] and f != law:
            raise ValueError("wrong held-out law")
        table = {}
        for a in ARMS:
            by_cell = table[a] = score(parts[a], f)
            gross, net, reads = evaluate(rows, a, f)
            direct = dict(old_regret=-old[a][0], old_net=old[a][1],
                          regret=512-gross, reads=reads, net=net)
            if by_cell != direct:
                mismatches.append([rank, a, by_cell, direct])
            hist[a][net] += 1
        v = verdict(table)
        counts.update(dict(**v, both=all(v.values()), laws=1))
        delta = table["option"]["net"] - table["ab_control"]["net"]
        paired["win" if delta > 0 else "loss" if delta < 0 else "tie"] += 1
    if counts["laws"] != 12870 or mismatches:
        raise ValueError((counts, mismatches))
    controls = {}
    for mode in ("useless", "universal", "late", "unavailable", "free"):
        controls[mode] = {a: evaluate(rows, a, law, price=0 if mode == "free" else 5,
                                      mode=mode) for a in ARMS}
    for label, rule in [("aligned", lambda h: ((h >> 2) ^ (h >> 1)) & 1),
                        ("contrary", lambda h: h & 1)]:
        f = "".join(str(rule(h)) for h in range(16))
        controls[label] = {a: evaluate(rows, a, f) for a in ARMS}
    return dict(draw=draw, worlds=N, totals=actual, predictions=verdict(actual),
                net_minus_present={a: t["net"] - actual["present"]["net"]
                                   for a, t in actual.items()},
                net_minus_full={a: t["net"] - actual["full"]["net"]
                                for a, t in actual.items()},
                census=counts, net_histograms=hist, option_vs_ab=paired,
                controls_gross_net_reads=controls, discrepancies=mismatches)


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))

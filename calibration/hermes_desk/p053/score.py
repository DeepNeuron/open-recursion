"""Pair opposite questions within each role before aggregation."""
from itertools import accumulate
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("valid", "yes", "correct", "flips", "both", "perfect_roles")
TOTALS = ("all_comparisons", "all_deletions", "all_proof_items", "qualified")


def pool(rows):
    table, tokens = {}, 0
    for (c, raw, n), expected in zip(rows, p.panel(), strict=True):
        if c != expected or c in table or type(raw) is not int or raw not in range(3):
            raise ValueError("panel")
        if type(n) is not int or not 1 <= n <= 2048:
            raise ValueError("usage")
        table[c] = raw
        tokens += n
    groups = {k: dict.fromkeys(FIELDS, 0) for k in p.GROUPS}
    totals = dict.fromkeys(TOTALS, 0)
    words = []
    for seat in range(6):
        row = [table[p.Case(seat, i, rev)] for i in range(26) for rev in range(2)]
        words.append("".join(map(str, row)))
        passed = []
        for name, size, end in zip(p.GROUPS, p.SIZES, accumulate(p.SIZES), strict=True):
            group = groups[name]
            perfect = True
            for i in range(end-size, end):
                a, b = row[2*i:2*i+2]
                key = int(p.ITEMS[i][2])
                group["valid"] += (a < 2) + (b < 2)
                group["yes"] += (a == 1) + (b == 1)
                group["correct"] += (a == key) + (b == 1-key)
                group["flips"] += {a, b} == {0, 1}
                both = (a, b) == (key, 1-key)
                group["both"] += both
                perfect &= both
            group["perfect_roles"] += perfect
            passed.append(perfect)
        totals["all_comparisons"] += all(passed[:3])
        totals["all_deletions"] += all(passed[4:6])
        totals["all_proof_items"] += all(passed[:6])
        totals["qualified"] += all(passed)
    return dict(calls=len(table), tokens=tokens, groups=groups, totals=totals), words


def vector(d):
    return ([d["groups"][k][f] for k in p.GROUPS for f in FIELDS] +
            [d["totals"][k] for k in TOTALS])


def release(rows):
    d, words = pool(rows)
    src = (HERE/"Counts.lean").read_text()
    src += f'\nexample : ProofReading.audit "{" ".join(words)}" = {vector(d)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Private.lean"
        path.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)], check=True,
                       timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return d

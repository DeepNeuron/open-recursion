"""Aggregate exact paired transitions. No individual answer leaves the runner."""
from itertools import product
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
MASKS = tuple(f"{i:04b}" for i in range(16))
EXTRA = ("stable_controls", "all_controls", "stable_both_directions", "all_both_directions")
WIDTH = 16 + 4 + 4 + 3 + len(EXTRA)


def empty():
    return dict(patterns=dict.fromkeys(MASKS, 0), hits=dict.fromkeys(p.BANKS, 0),
                controls=dict.fromkeys(p.BANKS, 0), overlap=dict.fromkeys(p.BANKS[1:], 0),
                checks=dict.fromkeys(EXTRA, 0))


def pool(rows):
    table = {}
    tokens = 0
    for (c, a, n), expected in zip(rows, p.panel(), strict=True):
        if c != expected or c in table or a not in ("0", "1"):
            raise ValueError("panel")
        if type(n) is not int or not 0 < n <= 2048:
            raise ValueError("usage")
        table[c] = a
        tokens += n
    data = {k: empty() for k in p.TASKS}
    encoded = []
    flags = {}
    for seat, x, t in p.blocks():
        cell = data[p.TASKS[min(2, t)]]
        word = f"{x}{t//2}{t%2}"
        passed, controls = [], []
        for i, name in enumerate(p.BANKS):
            def hit(sham, via):
                c = p.Case(seat, x, t, i, sham, via)
                return table[c] == p.solve(c)
            word += "".join(table[p.Case(seat, x, t, i, sham, v)]
                            for sham, v in product(range(2), repeat=2) if t or not sham)
            if not t:
                word += "00"  # ignored padding for unidentifiable shams
            two = [hit(0, v) for v in range(2)]
            passed.append(all(two))
            cell["hits"][name] += sum(two)
            if i == 0:
                first = two
            else:
                cell["overlap"][name] += sum(a and b for a, b in zip(first, two))
            ok = t != 0 and all(hit(1, v) for v in range(2))
            cell["controls"][name] += int(ok)
            controls.append(ok)
        encoded.append(word)
        mask = "".join(str(int(v)) for v in passed)
        cell["patterns"][mask] += 1
        stable, both = all(passed[:2]), all(passed)
        checks = cell["checks"]
        checks["stable_controls"] += int(stable and all(controls[:2]))
        checks["all_controls"] += int(both and all(controls))
        flags[seat, x, t] = stable, both
        if x:
            s, b = flags[seat, 0, t]
            checks["stable_both_directions"] += int(s and stable)
            checks["all_both_directions"] += int(b and both)
    return dict(calls=len(table), tokens=tokens, tasks=data), encoded


def totals(cell):
    return [n for group in cell.values() for n in group.values()]


def release(rows):
    report, encoded = pool(rows)
    counts = [totals(cell) for cell in report["tasks"].values()]
    src = (HERE/"Ground.lean").read_text()
    src += f'\nexample : Ground.audit "{" ".join(encoded)}" = {counts} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True, timeout=180,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return report

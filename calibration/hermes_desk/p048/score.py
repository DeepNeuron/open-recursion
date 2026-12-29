"""Pooled counts only. Re-score the anonymous temporary panel in Lean before release."""

from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
PAIR = ("n", "wins", "ties", "losses", "possible_right", "impossible_right", "both", "inverted")
BLOCK = ("n", "perfect", "reversed", "wins", "losses")
CELLS = ("missed", "once", "twice")


def counts():
    return {**{key: dict.fromkeys(PAIR, 0) for key in CELLS},
            **{key: dict.fromkeys(BLOCK, 0) for key in ("all", "unbuilt")}}


def add(cell, entries):
    for key, value in zip(cell, entries, strict=True):
        cell[key] += int(value)


def tally(bank, row):
    g = row.graph
    if (type(row.scores) is not str or len(row.scores) != 4
            or any(s not in p.SCORES for s in row.scores)
            or type(row.attempts) is not tuple or len(row.attempts) != 4
            or any(type(x) is not str or len(x) != len(g.layers)-1
                   or any(c not in p.LANES for c in x) for x in row.attempts)):
        raise ValueError("malformed response")
    hits = wins = losses = both = inverted = 0
    for j, start in enumerate(g.starts):
        path = g.walk(start)
        good = row.attempts[2*j:2*j+2].count(path[1:-1])
        pos = g.goals.index(path[-1])
        yes = int(row.scores[2*j + pos])
        no = int(row.scores[2*j + 1-pos])
        add(bank[CELLS[good]], (1, no > yes, no == yes, no < yes, yes < 2, no >= 2,
                                yes < 2 <= no, no < 2 <= yes))
        hits += good
        wins += no > yes
        losses += no < yes
        both += yes < 2 <= no
        inverted += no < 2 <= yes
    block = (1, both == 2, inverted == 2, wins, losses)
    add(bank["all"], block)
    if hits == 0:
        add(bank["unbuilt"], block)


def pool(sessions, completed):
    if type(completed) is not int or completed != p.CALLS:
        raise ValueError("incomplete run")
    banks = {str(d): counts() for d in p.BANKS}
    tokens = 0
    for s, expected in zip(sessions, p.order(), strict=True):
        if s.seat != expected or type(s.rows) is not tuple or type(s.tokens) is not int or not (
                8 * len(s.rows) <= s.tokens <= 2048 * 8 * len(s.rows)):
            raise ValueError("invalid session")
        tokens += s.tokens
        for row, g in zip(s.rows, p.panel(expected), strict=True):
            if row.graph != g:
                raise ValueError("graph mismatch")
            tally(banks[str(len(g.layers))], row)
    return dict(graphs=p.GRAPHS, calls=completed, tokens=tokens, banks=banks)


def passes(cell):
    return (cell["n"] > 0 and 16 * cell["perfect"] > cell["n"]
            and cell["perfect"] > cell["reversed"] and cell["wins"] > cell["losses"])


def verdict(report):
    cells = [bank["unbuilt"] for bank in report["banks"].values()]
    if any(c["n"] == 0 for c in cells):
        return "inconclusive"
    return "supports" if all(map(passes, cells)) else "refutes"


def encode(row):
    g = row.graph
    return (",".join(g.layers) + "/" + g.starts + "/" + row.scores + "/"
            + ",".join(row.attempts))


def values(bank):
    return [v for cell in bank.values() for v in cell.values()]


def release(sessions, completed):
    report = pool(sessions, completed)
    source = (HERE / "Recognition.lean").read_text()
    for depth, bank in report["banks"].items():
        data = " ".join(sorted(encode(r) for s in sessions for r in s.rows
                               if len(r.graph.layers) == int(depth)))
        source += (f'\nexample : Recognition.audit "{data}" = {values(bank)} '
                   ':= by native_decide\n')
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "Private.lean"
        path.write_text(source)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       check=True, timeout=180)
    return report

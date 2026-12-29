"""Compute all intersections before discarding role and item identity."""
from pathlib import Path
import subprocess
import tempfile
from . import protocol as p

HERE = Path(__file__).parent
PAIR = ("correct", "reversed", "yes_yes", "no_no", "invalid")
META = ("valid", "yes", "hits", "triples")
EDGES = ("fact_to_negated", "proof_to_supplied")
STATES = ("neither", "gain", "loss", "both")


def categorize(x, y, truth):
    if 2 in (x,y):
        return "invalid"
    if x == y:
        return "yes_yes" if x else "no_no"
    return "correct" if x == truth else "reversed"


def blanks(keys):
    return dict.fromkeys(keys, 0)


def pool(rows):
    table, tokens = {}, 0
    for (c, raw, n), expected in zip(rows, p.panel(), strict=True):
        if c != expected or c in table or type(raw) is not int or raw not in range(3):
            raise ValueError("panel")
        if type(n) is not int or not 1 <= n <= 2048:
            raise ValueError("usage")
        table[c] = raw
        tokens += n
    arms = {a: dict(**blanks(META), pairs={
        f: dict(positive=blanks(PAIR), negative=blanks(PAIR), blocks=0)
        for f in p.FORMS}) for a in p.ARMS}
    contrasts = {e: {f: blanks(STATES) for f in p.FORMS} for e in EDGES}
    controls = blanks(("valid", "hits", "perfect"))
    words = []
    for seat in range(6):
        blocks = {}
        word = []
        for a, name in enumerate(p.ARMS):
            cell = arms[name]
            correct = {}
            for i in range(8):
                row = [table[p.Case(seat,a,i,j)] for j in range(3)]
                word.extend(row)
                pos = p.truth(a, i)
                cell["valid"] += sum(v < 2 for v in row)
                cell["yes"] += row.count(1)
                cell["hits"] += sum(v == p.gold(p.Case(seat,a,i,j)) for j,v in enumerate(row))
                for j,f in enumerate(p.FORMS, 1):
                    category = categorize(row[0], row[j], pos)
                    cell["pairs"][f]["positive" if pos else "negative"][category] += 1
                    correct[i,f] = category == "correct"
                cell["triples"] += all(correct[i,f] for f in p.FORMS)
            for f in p.FORMS:
                for i in range(0 if a < 2 else 2, 4):
                    blocks[a,f,i] = correct[i,f] and correct[i+4,f]
                    cell["pairs"][f]["blocks"] += blocks[a,f,i]
        for edge, a in zip(EDGES, (0,3)):
            for f in p.FORMS:
                for i in range(0 if a == 0 else 2,4):
                    k = 2*blocks[a,f,i] + blocks[a+1,f,i]
                    contrasts[edge][f][STATES[k]] += 1
        ctrl = [table[p.Case(seat,5,i,0)] for i in range(2)]
        controls["valid"] += sum(v < 2 for v in ctrl)
        controls["hits"] += (ctrl[0] == 1) + (ctrl[1] == 0)
        controls["perfect"] += ctrl == [1,0]
        words.append("".join(map(str, word+ctrl)))
    return dict(calls=len(table), tokens=tokens, arms=arms,
                contrasts=contrasts, controls=controls), words


def vector(d):
    values = []
    for a in p.ARMS:
        row = d["arms"][a]
        values.extend(row[k] for k in META)
        for f in p.FORMS:
            pairs = row["pairs"][f]
            for key in ("positive", "negative"):
                values.extend(pairs[key][k] for k in PAIR)
            values.append(pairs["blocks"])
    for e in EDGES:
        for f in p.FORMS:
            values.extend(d["contrasts"][e][f][k] for k in STATES)
    return values + [d["controls"][k] for k in ("valid","hits","perfect")]


def verdict(d):
    m = d["contrasts"]["proof_to_supplied"]["not"]
    return ("supports" if m["gain"] > m["loss"] else
            "refutes" if m["gain"] < m["loss"] else "inconclusive")


def release(rows):
    d, words = pool(rows)
    src = (HERE/"Negation.lean").read_text()
    src += f'\nexample : Negation.audit "{" ".join(words)}" = {vector(d)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Private.lean"
        path.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)], check=True,
                       timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return d

"""Release only pooled counts after matching an independently calculated Lean vector."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
MASKS = tuple(f"{n:05b}" for n in range(32))


def pool(rows):
    table = {}
    tokens = 0
    for (case, answer, usage), expected in zip(rows, p.panel(), strict=True):
        if case != expected or case in table or answer not in ("0", "1"):
            raise ValueError("panel")
        if type(usage) is not int or not 1 <= usage <= 2048:
            raise ValueError("usage")
        table[case] = answer
        tokens += usage
    # Each form stores hits, answer changes and both-correct pairs by part.
    parts = {name: [[0, 0, 0] for _ in range(2)] for name in p.PARTS}
    passes = [[0]*5 for _ in range(2)]
    profiles = dict.fromkeys(MASKS, 0)
    structure = predictions = 0
    encoded = []
    for seat in range(6):
        forms = []
        for f in range(2):
            word = ""
            solved = []
            for i, name in enumerate(p.PARTS):
                cases = list(p.cells(seat, f, i))
                bits = [table[c] for c in cases]
                word += "".join(bits)
                hits = [table[c] == p.solve(c) for c in cases]
                solved.append(all(hits))
                for j in range(0, len(bits), 2):
                    stats = parts[name][f]
                    stats[0] += sum(hits[j:j+2])
                    stats[1] += int(bits[j] != bits[j+1])
                    stats[2] += int(all(hits[j:j+2]))
            encoded.append(word)
            forms.append(solved)
            for level in range(5):
                passes[f][level] += int(all(v for v, s in zip(solved, p.STAGES) if s == level))
        stable = [a and b for a,b in zip(*forms)]
        structure += int(all(stable[5:7]))
        predictions += int(all(stable[7:]))
        key = "".join(str(int(all(v for v,s in zip(stable,p.STAGES) if s == level)))
                      for level in range(5))
        profiles[key] += 1
    return dict(calls=len(table), tokens=tokens, parts=parts, passes=passes,
                structure=structure, predictions=predictions, profiles=profiles), encoded


def totals(d):
    return ([x for name in p.PARTS for pair in d["parts"][name] for x in pair]
            + d["passes"][0] + d["passes"][1] + [d["structure"], d["predictions"]]
            + [d["profiles"][k] for k in MASKS])


def release(rows):
    data, words = pool(rows)
    src = (HERE/"Ladder.lean").read_text()
    src += f'\nexample : Ladder.audit "{" ".join(words)}" = {totals(data)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp)/"Audit.lean"
        file.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(file)], check=True,
                       timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return data


def summary(hist):
    """Each role contributes one profile of exact passes across both wordings."""
    if set(hist) != set(MASKS) or any(type(n) is not int or n < 0 for n in hist.values()) or sum(hist.values()) != 6:
        raise ValueError("profiles")
    stable = [sum(n for k,n in hist.items() if k[i] == "1") for i in range(5)]
    prefix = [sum(n for k,n in hist.items() if k.startswith("1"*i)) for i in range(1,6)]
    violations = sum(n for k,n in hist.items() if "01" in k)
    verdict = ("refutes" if violations else "supports" if min(stable[1:]) >= 2 else "inconclusive")
    return stable, prefix, violations, verdict

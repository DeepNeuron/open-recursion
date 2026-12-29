"""Release pooled behavior on the two-bit domain after a separate Lean calculation."""
from itertools import product
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
CODES = tuple(f"{i:04b}" for i in range(16))
MASKS = tuple(f"{i:05b}" for i in range(32))
PASS = "0011"  # canonical output, target outer and distractor inner


def pool(rows):
    answers = {}
    tokens = 0
    for (c, a, n), expected in zip(rows, p.panel(), strict=True):
        if c != expected or c in answers or a not in ("0", "1"):
            raise ValueError("panel")
        if type(n) is not int or not 1 <= n <= 2048:
            raise ValueError("usage")
        answers[c] = int(a)
        tokens += n
    skills = {name: dict(tables=dict.fromkeys(CODES, 0), forms=[0, 0], positions=[0, 0],
                         exact=0, cue_switch=0, cue_solved=0) for name in p.SKILLS}
    profiles = dict.fromkeys(MASKS, 0)
    copy = dict(joint=dict.fromkeys(("00","01","10","11"),0), hits=[0,0], exact=[0,0])
    words = []
    for seat in range(6):
        words.append("".join(str(answers[c]) for c in p.cases(seat)))
        full = [True]*5
        repeat = [True]*2
        for f in range(2):
            paired = ""
            for index in range(2):
                hits = sum(answers[p.Case(seat,f,5+index,0,x,0)] == x for x in (0,1))
                copy["hits"][index] += hits
                repeat[index] &= hits == 2
                paired += str(int(hits == 2))
            copy["joint"][paired] += 1
            for side in range(2):
                pattern = ""
                for i, name in enumerate(p.SKILLS):
                    cell = skills[name]
                    code = ""
                    for target, other in product(range(2), repeat=2):
                        a, b = (other,target) if side else (target,other)
                        c = p.Case(seat,f,i,side,a,b)
                        code += str(answers[c] ^ int(i >= 3))
                    cell["tables"][code] += 1
                    success = code == PASS
                    pattern += str(int(success))
                    cell["forms"][f] += int(success)
                    cell["positions"][side] += int(success)
                    full[i] &= success
                    # Once per form and distinct input pair, change the cue alone.
                    if not side:
                        for a in (0,1):
                            l, r = [p.Case(seat,f,i,j,a,1-a) for j in (0,1)]
                            cell["cue_switch"] += int(answers[l] != answers[r])
                            cell["cue_solved"] += int(all(str(answers[c]) == p.solve(c) for c in (l,r)))
                profiles[pattern] += 1
        for i,name in enumerate(p.SKILLS):
            skills[name]["exact"] += int(full[i])
        for i in range(2):
            copy["exact"][i] += int(repeat[i])
    return dict(calls=len(answers), tokens=tokens, skills=skills,
                profiles=profiles, copy=copy), words


def vector(d):
    counts = []
    for name in p.SKILLS:
        s = d["skills"][name]
        counts.extend(s["tables"][k] for k in CODES)
        counts.extend(s["forms"] + s["positions"])
        counts.extend([s["exact"], s["cue_switch"], s["cue_solved"]])
    c = d["copy"]
    return (counts + [d["profiles"][k] for k in MASKS] +
            [c["joint"][k] for k in ("00","01","10","11")] + c["hits"] + c["exact"])


def release(rows):
    report, words = pool(rows)
    src = (HERE/"Conditional.lean").read_text()
    src += f'\nexample : Conditional.audit "{" ".join(words)}" = {vector(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Private.lean"
        path.write_text(src)
        subprocess.run(["lean","-j1","-DwarningAsError=true",str(path)],check=True,
                       timeout=180,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return report


def decision(h):
    if set(h) != set(MASKS) or any(type(n) is not int or n < 0 for n in h.values()) or sum(h.values()) != 24:
        raise ValueError("profiles")
    def count(a,s):
        return sum(n for k,n in h.items() if k[0] == a and k[2] == s)
    wins, losses = count("1","0"), count("0","1")
    return wins, losses, ("supports" if wins > losses else "refutes" if losses > wins else "inconclusive")


def metrics(h):
    """Single hits, target switches, distractor switches and solved target pairs."""
    def total(fn):
        return sum(n*fn(code) for code,n in h.items())
    return [total(lambda k:sum(a == b for a,b in zip(k,PASS))),
            total(lambda k:sum(k[i] != k[i+2] for i in (0,1))),
            total(lambda k:sum(k[i] != k[i+1] for i in (0,2))),
            total(lambda k:sum(k[i]+k[i+2] == "01" for i in (0,1)))]

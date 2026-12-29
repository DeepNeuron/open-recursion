"""Pair identical items before pooling. Invalid responses remain in the denominator."""
from itertools import product
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("control_valid","control_hits","control_capped","control_pass",
          "valid","hits","capped","first_symbol","complete","perfect","qualified",
          "cue_valid","cue_switch","cue_solved")
GROUPS = (range(2),range(2,10))


def pool(rows):
    table, tokens = {}, 0
    for (c,raw,n), expected in zip(rows,p.panel(),strict=True):
        if c != expected or c in table or type(raw) is not int or raw not in range(4):
            raise ValueError("panel")
        if type(n) is not int or not 1 <= n <= 2048:
            raise ValueError("usage")
        table[c] = raw
        tokens += n

    cells = [dict.fromkeys(FIELDS,0) for _ in range(16)]
    # Rows and columns in each matched matrix are invalid, wrong, correct.
    contrasts = {k:[[0]*9,[0]*9] for k in p.FACTORS}
    dual = [[0]*3 for _ in range(8)]
    words = []
    for seat in range(6):
        answers = [[table[p.Case(seat,a,i)] for i in range(10)] for a in range(16)]
        words.append("".join(str(x) for row in answers for x in row))
        states, passes = [], []
        for a,row in enumerate(answers):
            state = [0 if x>=2 else 1+int(p.alphabet(a)[x] == p.key(a)[p.gold(i)])
                     for i,x in enumerate(row)]
            states.append(state)
            c = cells[a]
            for name,group in zip(("control_",""),GROUPS):
                c[name+"valid"] += sum(state[i]>0 for i in group)
                c[name+"hits"] += sum(state[i]==2 for i in group)
                c[name+"capped"] += sum(row[i]==3 for i in group)
            supplied = state[:2] == [2]*2
            exact = state[2:] == [2]*8
            passes.append([supplied,exact,supplied and exact])
            c["control_pass"] += supplied
            c["complete"] += all(state[2:])
            c["perfect"] += exact
            c["qualified"] += supplied and exact
            c["first_symbol"] += row[2:].count(0)
            for i in (3,4):  # unequal slots, switch only the flag
                if state[i] and state[i+4]:
                    c["cue_valid"] += 1
                    c["cue_switch"] += row[i] != row[i+4]
                    c["cue_solved"] += state[i] == state[i+4] == 2
        for j,k in product(range(8),range(3)):
            dual[j][k] += passes[2*j][k] and passes[2*j+1][k]
        for name,bit in p.FACTORS.items():
            for a in range(16):
                if a & bit:
                    continue
                for g,group in enumerate(GROUPS):
                    for i in group:
                        contrasts[name][g][3*states[a][i]+states[a+bit][i]] += 1
    return dict(calls=len(table),tokens=tokens,cells=cells,contrasts=contrasts,dual=dual),words


def vector(d):
    return ([c[k] for c in d["cells"] for k in FIELDS] +
            [x for name in p.FACTORS for mat in d["contrasts"][name] for x in mat] +
            [x for row in d["dual"] for x in row])


def decision(matrix):
    n = sum(matrix[i] for i in (4,5,7,8))
    gain,loss = matrix[5],matrix[7]
    return (n,gain,loss, "inconclusive" if n<192 or gain==loss
            else "supports" if gain>loss else "refutes")


def release(rows):
    d, words = pool(rows)
    src = (HERE/"Apparatus.lean").read_text()
    src += f'\nexample : Apparatus.audit "{" ".join(words)}" = {vector(d)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Private.lean"
        path.write_text(src)
        subprocess.run(["lean","-j1","-DwarningAsError=true",str(path)],check=True,
                       timeout=180,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return d

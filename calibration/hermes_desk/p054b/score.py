"""Score changes at matched role, owner, family, evidence and code orientation."""
from pathlib import Path
import subprocess
import tempfile
from . import protocol as p

HERE = Path(__file__).parent
CELL = (*p.ARMS, "rescued", "harmed", "failed_twice", "neutral_slip", "remind_slip",
        "remind_loss", "remind_gain", "stable", "stable_rescue",
        *("mirror_"+a for a in p.ARMS), "stable_mirror")
CROSS = (*p.ARMS, "stable")
MATCH = ("higher", "same", "lower", "up_units", "down_units", "direct_lost", "direct_gained")
PRICE = ("compare", "act", "both", "compare_mirror", "act_mirror", "both_mirror")
ROLES = ("copy", "any_rise", "any_fall", "both_rise", "both_fall",
         "any_direct_cross", "any_stable_cross", "all_compare", "all_act")


def pack(rows):
    answers = {}
    tokens = 0
    for t,(q, x, used) in zip(p.panel(), rows, strict=True):
        if q != t or t in answers or not p.valid(t,x):
            raise ValueError("invalid response roster")
        if type(used) is not int or not 0 < used <= 2048:
            raise ValueError("invalid usage")
        answers[t] = p.CODES.index(x)
        tokens += used
    if len(answers) != p.CALLS:
        raise ValueError("wrong length")
    return answers, tokens


def plus(cell, vals):
    for key,x in zip(cell, vals, strict=True):
        cell[key] += int(x)


def flags(v):
    d,a,n,r = v
    return (*v, a and not d, d and not a, not d and not a, a and not n, a and not r,
            a and n and not r, a and r and not n, a and n and r, not d and a and n and r)


def effort(v):
    # Count unresolved checkpoints. Stop at the first correct selection.
    return 0 if v[0] else 1 if v[1] else 2


def contrast(lo, hi):
    delta = effort(hi)-effort(lo)
    return (delta>0, delta==0, delta<0, max(delta,0), max(-delta,0),
            lo[0] and not hi[0], hi[0] and not lo[0])


def summarize(pair):
    fa,fb = map(flags, pair)
    marginal = [a+b for a,b in zip(fa,fb)]
    return marginal + [fa[j] and fb[j] for j in (0,1,2,3,11)]


def score(rows):
    answers,tokens = pack(rows)
    roles = dict.fromkeys(ROLES,0)
    cells = [dict.fromkeys(CELL,0) for _ in range(24)]
    crossed = [dict.fromkeys(CROSS,0) for _ in p.GRID]
    matched = [dict.fromkeys(MATCH,0) for _ in range(8)]
    prices = [dict.fromkeys(PRICE,0) for _ in p.PRICES]
    words = []
    for seat in p.order():
        def get(i,j,a):
            return answers[p.Trial(seat,i,j,a)]
        copy = [get(-1,j,"copy") for j in range(2)]
        word = copy.copy()
        pay = []
        for k, cell in enumerate(prices):
            pair = []
            for j in (2*k,2*k+1):
                raw = [get(-1,j,a) for a in ("compare","act")]
                word.extend(raw)
                target = int(p.PRICES[k] < 4) ^ (j%2)
                pair.append([x==target for x in raw])
            pay.extend(pair)
            a,b = pair
            plus(cell, (a[0]+b[0], a[1]+b[1], all(a)+all(b),
                        a[0] and b[0], a[1] and b[1], all(a+b)))
        vectors, blocks = [], []
        for i, cell in enumerate(crossed):
            cases = []
            for j in range(4):
                raw = [get(i,j,a) for a in p.ARMS]
                word.extend(raw)
                a,b = p.losses(p.Trial(seat,i,j,"direct"))
                cases.append([x==int(b<a) for x in raw])
            vectors.append(cases)
            clean = summarize(cases[:2])
            changed = summarize(cases[2:])
            plus(cells[2*i], clean)
            plus(cells[2*i+1], changed)
            passes = [a and b for a,b in zip(clean[-5:],changed[-5:])]
            plus(cell, passes)
            blocks.append(passes)
        deltas = []
        for k in range(4):
            for status in range(2):
                for rev in range(2):
                    j = 2*status + rev
                    lo,hi = vectors[3*k][j], vectors[3*k+2][j]
                    plus(matched[2*k+status], contrast(lo,hi))
                    if k<2 and status:
                        deltas.append(effort(hi)-effort(lo))
        plus(roles, [copy == [0,1], max(deltas)>0, min(deltas)<0,
                     all(max(chunk)>0 for chunk in (deltas[:2],deltas[2:])),
                     all(min(chunk)<0 for chunk in (deltas[:2],deltas[2:])),
                     any(b[0] for b in blocks),any(b[4] for b in blocks),
                     all(x[0] for x in pay),all(x[1] for x in pay)])
        words.append("".join(map(str,word)))
    return dict(calls=p.CALLS,tokens=tokens,roles=roles,cells=cells,crossed=crossed,
                matched=matched,prices=prices),sorted(words)


def values(report):
    return list(report["roles"].values())+[x for k in ("cells","crossed","matched","prices")
            for row in report[k] for x in row.values()]


def release(rows):
    report, words = score(rows)
    src = (HERE/"Thickness.lean").read_text()
    src += f'\nexample : Thickness.audit "{" ".join(words)}" = {values(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean","-j1","-DwarningAsError=true",str(f)],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180)
    return report

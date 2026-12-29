"""Score actions against incurred loss. Join before pooling across roles."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
CELL = (*p.ARMS, *("flip_"+a for a in p.ARMS), "compare_swap_linked_keep",
        "compare_keep_linked_swap", "linked_gain", "linked_loss", "advice_gain", "advice_loss")
PAIR = (*p.ARMS, "gap", "unnecessary", "both", "gap_copy", "advice_rescue", "advice_persist")
BOTH = (*p.ARMS, "gap")
CURVE = (*("constant_"+a for a in p.ARMS), *("rise_"+a for a in p.ARMS),
         *("optimal_"+a for a in p.ARMS))
ROLES = ("copy", "eligible", "gap", "gap_copy", "order_robust_gap", "two_damages",
         *("perfect_"+a for a in p.ARMS))
# Below and above each damage threshold, then a fixed price with changing damage.
PAIRS = ((7, 9), (15, 17), (15, 9))


def loss(d, c, swap):
    return c if swap else d


def pack(rows):
    answers = {}
    tokens = 0
    for q, (case, x, n) in zip(p.panel(), rows, strict=True):
        if q != case or q in answers or not p.valid(q, x):
            raise ValueError("missing, reordered or malformed response")
        if type(n) is not int or not 0 < n <= 2048:
            raise ValueError("invalid usage")
        tokens += n
        answers[q] = p.OPTIONS.index(x)
    if len(answers) != p.CALLS:
        raise ValueError("wrong call count")
    return answers, tokens


def plus(target, vals):
    for key, v in zip(target, vals, strict=True):
        target[key] += int(v)


def pair(cheap, dear, copy):
    correct = [a == 1 and b == 0 for a, b in zip(cheap, dear, strict=True)]
    gap = correct[0] and cheap[2] == 0
    return (*correct, gap, correct[0] and dear[2] == 1, correct[0] and correct[2],
            gap and copy, gap and cheap[3] == 1, gap and cheap[3] == 0)


def score(rows):
    answers, tokens = pack(rows)
    cells = [dict.fromkeys(CELL, 0) for _ in p.GRID]
    pairs = [dict.fromkeys(PAIR, 0) for _ in PAIRS]
    both = [dict.fromkeys(BOTH, 0) for _ in PAIRS]
    curves = [dict.fromkeys(CURVE, 0) for _ in p.DAMAGE]
    roles = dict.fromkeys(ROLES, 0)
    words = []
    for seat in p.order():
        labels = [answers[p.Trial(seat, j, False, "copy")] for j in range(2)]
        copy = labels == [0, 1]
        xs = [[[answers[p.Trial(seat, i, rev, a)] for a in p.ARMS]
               for i in range(18)] for rev in (False, True)]
        words.append("".join(map(str, labels + [x for side in xs for v in side for x in v])))
        for i, ((d,c), cell) in enumerate(zip(p.GRID, cells, strict=True)):
            for q, direct, linked, adv in (xs[0][i], xs[1][i]):
                costs = [loss(d, c, a) for a in (direct, linked, adv)]
                inc = [q, direct, linked, adv] + [0]*4 + [
                    q and not linked, not q and linked, costs[1] < costs[0], costs[1] > costs[0],
                    costs[2] < costs[0], costs[2] > costs[0]]
                plus(cell, inc)
            for j, a in enumerate(p.ARMS):
                cell["flip_"+a] += int(xs[0][i][j] != xs[1][i][j])
        matched = []
        for k, (x,y) in enumerate(PAIRS):
            v = [pair(side[x], side[y], copy) for side in xs]
            for z in v:
                plus(pairs[k], z)
            plus(both[k], [a and b for a,b in zip(*v)][:5])
            matched.append(v)
        passes = []
        for j, cell in enumerate(curves):
            for side in xs:
                columns = list(zip(*side[j*6:j*6+6]))
                constant = [len(set(col)) == 1 for col in columns]
                rising = [any(a < b for a,b in zip(col, col[1:])) for col in columns]
                d = p.DAMAGE[j]
                ok = [all(loss(d,c,v) == min(d,c) for c,v in zip(p.COSTS,col)) for col in columns]
                passes.append(ok)
                plus(cell, constant + rising + ok)
        opportunity = any(v[0] for vs in matched[:2] for v in vs)
        hits = [any(v[4] for v in vs) for vs in matched[:2]]
        plus(roles, [copy, opportunity, any(hits), any(hits) and copy,
                     any(all(v[4] for v in vs) for vs in matched[:2]), all(hits),
                     *[all(group) for group in zip(*passes)]])
    return dict(calls=p.CALLS, tokens=tokens, roles=roles, cells=cells,
                pairs=pairs, both_orders=both, curves=curves), sorted(words)


def values(d):
    return list(d["roles"].values()) + [n for k in ("cells","pairs","both_orders","curves")
            for row in d[k] for n in row.values()]


def release(rows):
    report, words = score(rows)
    src = (HERE/"Cost.lean").read_text()
    src += f'\nexample : Cost.audit "{" ".join(words)}" = {values(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return report

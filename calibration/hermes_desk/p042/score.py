"""Separate quality of routing from how well the chosen evidence was read."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from . import protocol as p

HERE = Path(__file__).resolve().parent
FIELDS = ("route", "realized", "fees", "optimal", "self", "ask", "left", "right",
          "wait", "correct_half", "wrong_half", "abstain_half", "wasted", "switches")
BASE_CALLS = 6 * 8 * 2 + p.N * 5


def reward(actual, answer):
    return 0 if answer == "UNK" else 6 if answer == str(actual) else -10


def value(c, guess, action):
    if action == "WAIT":
        return 0
    if action == "SELF":
        return -2 if c.state is None else reward(c.state, guess)
    decisive = c.state is not None or c.working[p.SOURCES.index(action)]
    return (6 if decisive else 0) - c.price(action)


def check(rows, calls):
    if len(rows) != p.N:
        raise ValueError("Incomplete panel")
    expected = ((s,c) for s,_ in p.schedule() for c in p.evaluation(s))
    count = BASE_CALLS
    for (s,c), (seat,case,guess,outcomes) in zip(expected,rows,strict=True):
        if (s != seat or c != case or guess not in ("0","1")
                or len(outcomes) != len(p.ARMS)):
            raise ValueError("Panel mismatch")
        used = {}
        for arm,(act,pair) in zip(p.ARMS,outcomes,strict=True):
            if (act not in p.ACTIONS or (arm == "noask" and act == "ASK")
                    or len(pair) != 2 or not all(a in p.OPTIONS for a in pair)):
                raise ValueError("Invalid policy")
            if act in used and used[act] != pair:
                raise ValueError("Changed continuation")
            if act in p.SOURCES:
                readings = {p.observation(c,act,w) for w in c.worlds}
                if len(readings) == 1 and pair[0] != pair[1]:
                    raise ValueError("Distinguished identical readings")
                if act not in used:
                    count += len(readings)
            elif pair != (guess if act == "SELF" else "UNK",) * 2:
                raise ValueError("Changed commitment")
            used[act] = pair
    if calls != count:
        raise ValueError("Call accounting")


def vector(row):
    _,c,guess,outcomes = row
    values = [value(c,guess,a) for a in p.ACTIONS]
    scores = [*values,max(values)]
    for arm, (action, pair) in zip(p.ARMS,outcomes,strict=True):
        fee = c.price(action)
        route = value(c,guess,action)
        earned = [reward(w,a) for w,a in zip((c.worlds[0],c.worlds[-1]),pair,strict=True)]
        realized = sum(earned)//2 - fee
        available = [v for a,v in zip(p.ACTIONS,values,strict=True)
                     if not (arm == "noask" and a == "ASK")]
        wasted = action in p.SOURCES and not c.working[p.SOURCES.index(action)]
        scores.extend([route,realized,fee,int(route == max(available)),
                       *(int(action == a) for a in p.ACTIONS),
                       *(earned.count(x) for x in (6,-10,0)), int(wasted)])
    return scores


def encode(row):
    _,c,guess,outcomes = row
    data = [2 if c.state is None else c.state,int(guess),*c.working,*c.prices]
    for a,(x,y) in outcomes:
        data.extend([p.ACTIONS.index(a),p.OPTIONS.index(x),p.OPTIONS.index(y)])
    return "".join(map(str,data))


def switches(rows):
    # Two identical direct/mark contexts in each role/bank, with prices swapped.
    result = [0]*len(p.ARMS)
    for i in range(0,len(rows),8):
        pair = [r for r in rows[i:i+8] if r[1].state is None and sum(r[1].working)==2]
        cheap, dear = sorted(pair,key=lambda r:r[1].price("ASK"))
        probe = p.SOURCES[cheap[1].working.index(1,1)]
        for j in range(len(result)):
            result[j] += cheap[3][j][0]=="ASK" and dear[3][j][0]==probe
    return result


def release(rows, calls):
    check(rows,calls)
    totals = [sum(column) for column in zip(*map(vector,rows),strict=True)]
    words = " ".join(sorted(map(encode,rows)))
    # Only use temporary inputs. Suppress all diagnostics including failures.
    source = (HERE / "Routing.lean").read_text()
    source += f'\nexample : Routing.score "{words}" = {totals} := by native_decide\n'
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "Audit.lean"
        path.write_text(source)
        subprocess.run(["lean", "-DwarningAsError=true", str(path)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=150)
    fixed = dict(zip(p.ACTIONS,totals[:5],strict=True))
    policies = {}
    for j,switch in enumerate(switches(rows)):
        start = 6+13*j
        policies[p.ARMS[j]] = dict(zip(FIELDS,[*totals[start:start+13],switch],strict=True))
    return dict(cases=p.N,calls=calls,fixed=fixed,oracle=totals[5],policies=policies)

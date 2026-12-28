"""Matched slot accounting. Never replace an earlier model answer with the oracle."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
START = ("chose_x","valid_slots","valid_pairs","anchor","coherent",
         "copy_all","lookup_x","lookup_y","lookup_p","lookup_all",
         "any_eligible","any_stale","any_clean_stale","any_complete_change")
ARM = ("root","slots","pair","anchor","ledger","fresh","transfer","full",
       "root_ledger","root_transfer","follows_selected","rival_signature",
       "valid_kept","valid_lost","other_fixed","other_wrong","anchor_damage",
       "root_valid","root_stale","eligible","stale","clean_eligible","clean_stale",
       "coherent_root","coherent_full","archive_only","perfect_lookup","perfect_lookup_full")
PAIR = ("both","left_only","right_only","neither")


def add(d, items):
    for k,v in zip(d,items,strict=True):
        d[k] += int(v)


def pack(rows):
    tokens = 0
    answers = {}
    for trial,(q,x,n) in zip(p.panel(),rows,strict=True):
        if trial != q or q in answers or not p.valid(q,x):
            raise ValueError("invalid response roster")
        if type(n) is not int or not 0 < n <= 2048:
            raise ValueError("invalid usage")
        tokens += n
        answers[q] = q.alphabet().index(x)
    if len(answers) != p.CALLS:
        raise ValueError("incomplete")
    return answers,tokens


def measure(old, initial, rows, arm, branch, baseline, lookup):
    rule = p.gold(old,arm)
    change = rule != old
    root = branch[0] == rule
    target = [row[rule] for row in rows]
    hits = [x==y for x,y in zip(branch[1:],target,strict=True)]
    pair,anchor,transfer = all(hits[:2]),hits[2],all(hits[3:])
    ledger = pair and anchor
    full = root and ledger and transfer
    valid = [x == row[old] for x,row in zip(initial,rows[:3],strict=True)]
    coherent = all(valid)
    def knows(k,j):
        return lookup[k,rows[j]] == rows[j][k]
    perfect = all(knows(rule,j) for j in range(5))
    ok = [j for j in range(2) if valid[j]]
    kept = sum(hits[j] for j in ok)
    other = sum(hits[:2])-kept
    eligible = [j for j in ok if change and root and baseline[0]==old
                and baseline[1+j]==initial[j]]
    clean = [j for j in eligible if knows(old,j) and knows(rule,j)]
    stale = sum(not hits[j] for j in eligible)
    strict = sum(not hits[j] for j in clean)
    flags = [root,sum(hits[:2]),pair,anchor,ledger,sum(hits[3:]),transfer,full,
             root and ledger,root and transfer,
             all(y==r[branch[0]] for y,r in zip(branch[1:],rows,strict=True)),
             all(y==r[1-old] for y,r in zip(branch[1:],rows,strict=True)),
             kept,len(ok)-kept,other,2-len(ok)-other,valid[2] and not anchor,
             root*len(ok),root*(len(ok)-kept)*change,len(eligible),stale,len(clean),strict,
             coherent and root,coherent and full,root and ledger and not transfer,perfect,perfect and full]
    return flags, (root,root and ledger,full), (len(eligible),stale,strict,change and full)


def score(rows):
    answers,tokens = pack(rows)
    start = dict.fromkeys(START,0)
    arms = [dict.fromkeys(ARM,0) for _ in p.ARMS]
    # dialogue vs text by audit, then revise vs expand by format
    pairs = [[dict.fromkeys(PAIR,0) for _ in range(3)] for _ in range(5)]
    words = []
    for seat in p.order():
        def get(h,a,n):
            return [answers[p.Trial(seat,h,a,i)] for i in range(n)]
        copy = get(-1,-1,3)
        word = copy+get(-1,0,24)
        lookup = dict(zip(p.CONTROL,word[3:],strict=True))
        correct = [sum(lookup[k,row]==row[k] for row in p.ROWS) for k in range(3)]
        counts = [0]*5
        cover = [False]*4
        for h in range(4):
            choice = get(h,-1,4)
            old,*initial = choice
            word.extend(choice)
            cases = p.cases(h,old)
            ok = [x==row[old] for x,row in zip(initial,cases[:3],strict=True)]
            for j,n in enumerate([old==0,sum(ok[:2]),all(ok[:2]),ok[2],all(ok)]):
                counts[j] += n
            branches = [get(h,a,6) for a in range(6)]
            results = []
            for a,branch in enumerate(branches):
                word.extend(branch)
                flags,events,coverage = measure(old,initial,cases,a,branch,branches[3*(a//3)],lookup)
                add(arms[a],flags)
                results.append(events)
                if a<3:
                    cover = [x or bool(y) for x,y in zip(cover,coverage,strict=True)]
            for group,(l,r) in zip(pairs,[(0,3),(1,4),(2,5),(1,2),(4,5)],strict=True):
                for d,x,y in zip(group,results[l],results[r],strict=True):
                    add(d,(x and y,x and not y,y and not x,not x and not y))
        add(start,[*counts,copy==[0,1,2],*correct,sum(correct)==24,*cover])
        words.append("".join(map(str,word)))
    return dict(calls=p.CALLS,tokens=tokens,start=start,arms=arms,pairs=pairs),sorted(words)


def counts(d):
    return list(d["start"].values())+[x for a in d["arms"] for x in a.values()]+[
        x for group in d["pairs"] for row in group for x in row.values()]


def release(rows):
    report,words = score(rows)
    src = (HERE/"Repair.lean").read_text()
    src += f'\nexample : Repair.audit "{" ".join(words)}" = {counts(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean","-j1","-DwarningAsError=true",str(f)],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180)
    return report

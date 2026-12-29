"""Bind a complete panel, check reuse, and emit only whole-panel margins."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from . import protocol as p

HERE = Path(__file__).resolve().parent
FIELDS = ("all_six_paid", "witness", "direct_route", "chain_route", "direct",
          "chain", "gained", "lost", "direct_paid", "chain_paid", "recovered",
          "direct_wait", "chain_wait", "direct_false_hold", "chain_false_hold")


def check(row):
    c, iso, chain, raw, calls = row
    # Rebuild every visible prompt/answer from the row. Equal prompts have
    # exactly one cached answer, even after a wrong upstream decision.
    if len(iso)!=6 or len(chain)!=6 or len(raw)!=2:
        raise ValueError("Malformed response")
    answers = {}

    def bind(stage, prior, reply):
        text, choices = p.question(c,stage,prior)
        key = text,choices
        if reply not in choices or answers.setdefault(key,reply) != reply:
            raise ValueError("Illegal or inconsistent continuation")

    g = p.targets(c)
    for j,x in enumerate((None,g[0],g[1],g[2],g[3] if g[3]!="WAIT" else "ASK",g[4])):
        bind(j,x,iso[j])
    for j in range(4):
        bind(j,None if j==0 else chain[j-1],chain[j])
    bind(6,None,raw[0])
    if chain[3]=="WAIT":
        if chain[4:] != (None,"UNK"):
            raise ValueError("Unexpected purchase")
    else:
        bind(4,chain[3],chain[4])
        bind(5,chain[4],chain[5])
    if raw[0]!="WAIT":
        bind(7,raw[0],raw[1])
    elif raw[1]!="UNK":
        raise ValueError("Unexpected answer")
    if type(calls) is not int or calls != len(answers):
        raise ValueError("Call accounting")


def vector(row):
    c, iso, chain, raw, _ = row
    g = p.targets(c)
    hits = [x==y for x,y in zip(iso,g,strict=True)]
    paid = g[3]!="WAIT"
    first = next((i for i in range(6 if paid else 4) if chain[i]!=g[i]),6)
    dr, cr = raw[0]==g[3], chain[3]==g[3]
    direct, linked = dr and raw[1]==g[5], cr and chain[5]==g[5]
    complete = paid and all(hits)
    return list(map(int, [*hits, *(i==first for i in range(7)),
                          complete, complete and not direct, dr, cr, direct, linked,
                          linked and not direct, direct and not linked,
                          direct and paid, linked and paid, linked and first<6,
                          raw[0]=="WAIT", chain[3]=="WAIT",
                          dr and paid and raw[1]=="UNK", cr and paid and chain[5]=="UNK"]))


def encode(row):
    c, iso, chain, raw, _ = row
    def digits(outputs):
        return "".join("z" if x is None else format(options.index(x),"x")
                       for options,x in zip(p.CHOICES,outputs,strict=True))
    return (digits(p.targets(c)) + digits(iso) + digits(chain)
            + str(p.ROUTES.index(raw[0])) + str(p.ANSWERS.index(raw[1])))


def release(rows,calls):
    if len(rows)!=p.N or calls!=sum(row[-1] for row in rows):
        raise ValueError("Incomplete panel")
    for expected,row in zip(p.cases(),rows,strict=True):
        if row[0]!=expected:
            raise ValueError("Panel binding")
        check(row)
    counts = [sum(xs) for xs in zip(*map(vector,rows),strict=True)]
    words = " ".join(sorted(map(encode,rows)))
    proof = (HERE/"Localize.lean").read_text()
    proof += f'\nexample : Localize.audit "{words}" = {counts} := by native_decide\n'
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"Rescore.lean"
        path.write_text(proof)
        subprocess.run(["lean","-DwarningAsError=true",str(path)],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=120)
    return dict(cases=p.N,calls=calls,isolated=counts[:6],first_error=counts[6:13],
                comparisons=dict(zip(FIELDS,counts[13:],strict=True)))

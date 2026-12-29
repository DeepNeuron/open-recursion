"""Check the roster and publish only pooled statistics after a private Lean recount."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("accepted_clean", "rejected_bad", "paired", "inverted", "changed_rules",
          "audit_four", "located_clean", "located_bad", "joint_bad", "joint_four",
          "rejected_end", "located_end", "joint_end")
ROLES = ("copy_audit", "copy_location", "copy_all", "any_audit", "any_joint", "transfer")


def pack(rows):
    answers = {}
    tokens = 0
    for t, (case, x, n) in zip(p.panel(), rows, strict=True):
        if t != case or t in answers or not p.valid(t, x):
            raise ValueError("missing, reordered or malformed response")
        if type(n) is not int or not 0 < n <= 2048:
            raise ValueError("invalid usage")
        tokens += n
        answers[t] = x
    if len(answers) != p.CALLS:
        raise ValueError("wrong call count")
    return answers, tokens


def summarize(gold, accepted, guesses):
    clean = (0, 3)
    bad = (1, 2)
    ok = [v == (k == 0) for v, k in zip(accepted, gold, strict=True)]
    found = [v == k for v, k in zip(guesses, gold, strict=True)]
    return (sum(ok[i] for i in clean), sum(ok[i] for i in bad),
            sum(ok[i] and ok[j] for i, j in zip(clean, bad)),
            sum(not ok[i] and not ok[j] for i, j in zip(clean, bad)),
            sum(accepted[i] != accepted[i+2] for i in range(2)), all(ok[:4]),
            sum(found[i] for i in clean), sum(found[i] for i in bad),
            sum(ok[i] and found[i] for i in bad), all(ok[:4] + found[:4]),
            ok[4], found[4], ok[4] and found[4])


def transfer(indices):
    return any(all(x != y for x, y in zip(p.BLOCKS[a], p.BLOCKS[b]))
               for a in indices for b in indices)


def encode(item, accepted, guess):
    return ("".join(str(x) for f in item.maps for x in f)
            + "".join(map(str, item.path)) + str(int(accepted)) + str(guess))


def score(rows):
    answers, tokens = pack(rows)
    cells = [dict.fromkeys(FIELDS, 0) for _ in p.BLOCKS]
    confusion = [[0]*5 for _ in range(5)]
    roles = dict.fromkeys(ROLES, 0)
    words = []
    for seat in p.order():
        copy = [[answers[p.Trial(seat, -1, i, t)] for i in range(len(opts))]
                for t, opts in enumerate(p.CHOICES)]
        chunks = ["".join(x[0] for group in copy for x in group)]
        audited, joint = [], []
        for b, cell in enumerate(cells):
            items = p.block(seat, b)
            yes = [answers[p.Trial(seat, b, i, 0)] == "Yes" for i in range(5)]
            loc = [int(answers[p.Trial(seat, b, i, 1)]) for i in range(5)]
            gold = [item.first() for item in items]
            _, kind, k = p.BLOCKS[b]
            faults = (k,) if kind == "merge" else (k, k+1)
            if [x.errors() for x in items] != [(), faults, faults, (), (4,)]:
                raise ValueError("misconstructed block")
            for i, item in enumerate(items):
                confusion[gold[i]][loc[i]] += 1
                chunks.append(encode(item, yes[i], loc[i]))
            counts = dict(zip(FIELDS, summarize(gold, yes, loc), strict=True))
            for key, n in counts.items():
                cell[key] += int(n)
            if counts["audit_four"]:
                audited.append(b)
            if counts["joint_four"]:
                joint.append(b)
        flags = [tuple(xs) == opts for xs, opts in zip(copy, p.CHOICES)]
        for key, flag in zip(ROLES, flags + [all(flags), bool(audited), bool(joint),
                                             transfer(joint)], strict=True):
            roles[key] += int(flag)
        words.append("/".join(chunks))
    return dict(calls=p.CALLS, tokens=tokens, roles=roles, blocks=cells,
                confusion=confusion), sorted(words)


def values(report):
    return ([report["roles"][k] for k in ROLES] +
            [b[k] for b in report["blocks"] for k in FIELDS] +
            [x for row in report["confusion"] for x in row])


def release(rows):
    report, words = score(rows)
    src = (HERE/"Integrity.lean").read_text()
    src += f'\nexample : Integrity.audit "{" ".join(words)}" = {values(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return report

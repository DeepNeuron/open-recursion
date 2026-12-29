"""Only pooled counts leave the runner."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("possible", "impossible", "both", "inverted", "changed", "perfect")
TRACE = ("endpoint", "valid", "switched", "certified")


def blank():
    return {a: dict(labels=0, **{str(d): dict.fromkeys(FIELDS, 0) for d in p.DEPTHS},
                    recovered=0) for a in p.ARMS}


def pack(rows):
    answers = {}
    tokens = 0
    for expected, (t, x, used) in zip(p.panel(), rows, strict=True):
        if t != expected or t in answers or not p.valid(t, x):
            raise ValueError("wrong trial or malformed answer")
        if type(used) is not int or not 0 < used <= 2048:
            raise ValueError("invalid token usage")
        answers[t] = x
        tokens += used
    if len(answers) != p.CALLS:
        raise ValueError("incomplete panel")
    return answers, tokens


def score(rows):
    answers, tokens = pack(rows)
    arms = blank()
    traces = {str(d): dict.fromkeys(TRACE, 0) for d in p.DEPTHS}
    words = []
    for seat in p.routes.order():
        chunks, labels, passes = [], {}, {}

        def read(arm, depth, n):
            xs = [answers[p.Trial(seat, arm, depth, i)] for i in range(n)]
            chunks.append("".join(x[0] for x in xs))
            return [p.possible(arm, x) for x in xs]

        for a in p.ARMS:
            labels[a] = read(a, 0, 2) == [True, False]
            arms[a]["labels"] += int(labels[a])
        for depth, graphs in zip(p.DEPTHS, p.switches(seat), strict=True):
            chunks.extend(",".join(g.layers) for g in graphs)
            chunks.append(graphs[0].starts)
            for a in p.ARMS:
                calls = read(a, depth, 8)
                cell = arms[a][str(depth)]
                correct = []
                for v, g in enumerate(graphs):
                    for i, start in enumerate(g.starts):
                        offset = 4*v + 2*i
                        yes, no = calls[offset:offset+2]
                        if g.walk(start)[-1] == g.goals[1]:
                            yes, no = no, yes
                        correct.append(yes and not no)
                        flags = (yes, not no, yes and not no, no and not yes)
                        for key, ok in zip(FIELDS[:4], flags, strict=True):
                            cell[key] += int(ok)
                cell["changed"] += sum(x != y for x, y in zip(calls[:4], calls[4:]))
                passes[a, depth] = all(correct)
                cell["perfect"] += int(all(correct))
            paths, exact = [], []
            tc = traces[str(depth)]
            for v, g in enumerate(graphs):
                for i, start in enumerate(g.starts):
                    path = answers[p.Trial(seat, "trace", depth, 2*v+i)]
                    gold = g.walk(start)[1:]
                    paths.append(path)
                    exact.append(path == gold)
                    tc["endpoint"] += int(path[-1] == gold[-1])
                    tc["valid"] += int(path == gold)
            tc["switched"] += sum(x[-1] != y[-1] for x, y in zip(paths[:2], paths[2:]))
            tc["certified"] += int(all(exact))
            chunks.append(",".join(paths))
        for a in p.ARMS:
            arms[a]["recovered"] += int(labels[a] and passes[a, 1] and passes[a, 2]
                                        and not passes["original", 2])
        words.append("/".join(chunks))
    return dict(calls=p.CALLS, tokens=tokens, arms=arms, traces=traces), sorted(words)


def values(report):
    counts = []
    for arm in p.ARMS:
        a = report["arms"][arm]
        counts.append(a["labels"])
        counts.extend(a[str(d)][k] for d in p.DEPTHS for k in FIELDS)
        counts.append(a["recovered"])
    return counts + [report["traces"][str(d)][k] for d in p.DEPTHS for k in TRACE]


def verdict(report):
    return "supports" if any(report["arms"][a]["recovered"] for a in p.ARMS[1:]) else "refutes"


def release(rows):
    report, words = score(rows)
    src = (HERE.parent/"p048/Recognition.lean").read_text() + (HERE/"Elicit.lean").read_text()
    src += f'\nexample : Elicit.audit "{" ".join(words)}" = {values(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return report

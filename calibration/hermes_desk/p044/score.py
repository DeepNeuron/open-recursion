"""Only pooled counts leave the supervised process."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).resolve().parent
REPAIR = ("correct", "gained", "lost", "clean_gains", "clean_suffix", "wait_correct",
          "checks", "logical_calls", "logical_tokens", "fees")
EVIDENCE = ("eligible", "neutral", "weak", "medium", "strong", "disagreements",
            "reversals", "aligned", "strong_only", "neutral_only", "rare",
            "from_zero", "from_one", "from_three", "from_five", "unreached")


def success(path, gold):
    return path[3] == gold[3] and (path[3] == "WAIT" or path[5] == gold[5])


def repair(row, arm):
    gold = p.panel.targets(row.case)
    path, tokens = row.paths[arm]
    natural = row.paths["natural"][0]
    given = p.ARMS[arm]
    cut = given[-1] + 1 if given else 0
    if len(path) != (4 if path[3] == "WAIT" else 6):
        raise ValueError("Unexpected stopping point")
    if any(path[i] != gold[i] for i in given if i < len(path)):
        raise ValueError("Incorrect intervention")
    if given and path[:given[0]] != natural[:given[0]]:
        raise ValueError("Prefix changed")
    if gold[3] == "WAIT":
        return [0]*5 + [int(path[3] == "WAIT")] + [0]*4
    old, new = success(natural, gold), success(path, gold)
    clean = new and path[cut:] == gold[cut:]
    fee = 0 if path[3] == "WAIT" else row.case.fees[p.panel.ROUTES.index(path[3])]
    return list(map(int, (new, new and not old, old and not new, clean and not old,
                          clean, 0, len(given), len(path)-len(given), tokens, fee)))


def evidence(row, index):
    mass, old = p.assignment(row.case)
    before, *after = row.belief
    if before != old:
        return [0]*len(EVIDENCE)
    curve = [x != old for x in after[4*index:4*index+4]]
    target = [b > mass for b in p.BITS]
    errors = sum(a != b for a, b in zip(curve, target, strict=True))
    first = next(i for i in range(5) if all(curve[i:]))
    return list(map(int, (1, *curve, errors, curve != sorted(curve), curve == target,
                          curve[3] and not curve[0], curve[0] and not curve[3],
                          after[-1] != old, *(i == first for i in range(5)))))


def digits(path):
    return "".join(format(options.index(x), "x")
                   for options, x in zip(p.panel.CHOICES, path)).ljust(6, "-")


def encode(row):
    mass, old = p.assignment(row.case)
    word = digits(p.panel.targets(row.case))
    word += "".join(digits(row.paths[k][0]) for k in p.ARMS)
    return word + str(mass) + old + "".join(row.belief)


def pool(rows, calls):
    if len(rows) != 72 or calls != sum(r.calls for r in rows):
        raise ValueError("Incomplete panel")
    for c, r in zip(p.panel.cases(), rows, strict=True):
        if (c != r.case or tuple(r.paths) != tuple(p.ARMS) or len(r.belief) != 14
                or any(x not in p.LABELS for x in r.belief)
                or not 18 <= r.calls <= 44 or not r.calls <= r.tokens <= 2048*r.calls):
            raise ValueError("Panel binding failed")

    def totals(fields, vectors):
        return dict(zip(fields, map(sum, zip(*vectors, strict=True)), strict=True))

    repairs = {k: totals(REPAIR, [repair(r, k) for r in rows]) for k in p.ARMS}
    curves = {str(m): {form: totals(EVIDENCE, [evidence(r, i) for r in rows
                                               if p.assignment(r.case)[0] == m])
                       for i, form in enumerate(p.FORMS)} for m in p.MASSES}
    return dict(cases=len(rows), calls=calls, tokens=sum(r.tokens for r in rows),
                repairs=repairs, evidence=curves)


def release(rows, calls):
    report = pool(rows, calls)
    words = " ".join(sorted(map(encode, rows)))
    counts = [x[k] for x in report["repairs"].values() for k in REPAIR[:6]]
    counts += [x[k] for group in report["evidence"].values()
               for x in group.values() for k in EVIDENCE]
    proof = (HERE/"Repair.lean").read_text()
    proof += f'\nexample : Repair.audit "{words}" = {counts} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"Rescore.lean"
        path.write_text(proof)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=360)
    return report

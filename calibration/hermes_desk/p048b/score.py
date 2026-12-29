"""Python scoring and independent finite Lean evaluation before release."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("cause", "counterfactual", "falsifier", "exact", "coherent", "twins",
          "reversed", "cause_changed")
JOINT = ("consistent", "correct", "complete", "cf_informative", "test_informative")


def normalize(bank, answer):
    return answer[0] + str(int(answer[1]) ^ int(bank == 2)) + answer[2]


def pool(rows):
    lookup = {}
    tokens = 0
    for (case, answer, used), ref in zip(rows, p.panel(), strict=True):
        if case != ref or case in lookup or answer not in p.ANSWERS:
            raise ValueError("invalid case or answer")
        if type(used) is not int or not 0 < used <= 2048:
            raise ValueError("usage")
        lookup[case] = answer
        tokens += used
    cells = {k: dict.fromkeys(FIELDS, 0) for k in p.BANKS}
    joint = dict.fromkeys(JOINT, 0)
    encoded = []
    for seat in range(6):
        for key in p.ANSWERS:
            u, b, q = map(int, key)
            record = key
            normalized = [set(), set()]
            correct = [True, True]
            for i, name in enumerate(p.BANKS):
                c = cells[name]
                cases = [p.Case(seat, u, b, q, i, v) for v in (0, 1)]
                guesses = [lookup[x] for x in cases]
                record += "".join(guesses)
                for v, (item, word) in enumerate(zip(cases, guesses, strict=True)):
                    target = p.solve(item)
                    for j, field in enumerate(FIELDS[:3]):
                        c[field] += int(word[j] == target[j])
                    c["exact"] += int(word == target)
                    c["coherent"] += int(word == p.solve(item, int(word[0])))
                    normalized[v].add(normalize(i, word))
                    correct[v] &= word == target
                c["twins"] += int(guesses == [p.solve(x) for x in cases])
                c["reversed"] += int(guesses == [p.solve(x) for x in reversed(cases)])
                c["cause_changed"] += int(guesses[0][0] != guesses[1][0])
            joint["consistent"] += sum(len(s) == 1 for s in normalized)
            joint["correct"] += sum(correct)
            joint["complete"] += int(all(correct))
            joint["cf_informative" if u != b else "test_informative"] += int(all(correct))
            encoded.append(record)
    return dict(calls=len(lookup), tokens=tokens, banks=cells, joint=joint), encoded


def release(rows):
    report, records = pool(rows)
    counts = [v for r in report["banks"].values() for v in r.values()]
    counts += list(report["joint"].values())
    source = (HERE/"Transfer.lean").read_text()
    source += f'\nexample : Transfer.audit "{" ".join(records)}" = {counts} := by native_decide\n'
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/"Audit.lean"
        path.write_text(source)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)],
                       check=True, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return report

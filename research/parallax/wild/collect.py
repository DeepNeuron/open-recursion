"""Frozen inference protocol for PARALLAX-057. No model state between queries."""
import csv
import hashlib
from itertools import groupby, product
import json
from pathlib import Path
import random
import subprocess
import sys

from calibration.hermes_desk.benchmark import MODELS, SEATS
from calibration.hermes_desk.collect import WEIGHTS

HERE = Path(__file__).parent
CASES = json.loads((HERE.parent / "coverage/cases.json").read_text())
# (digit for the skill, first digit printed), followed by the canonical intervention
MENUS = ((1, 1), (1, 2), (2, 1), (2, 2))
HEADER = ["seat", "case", "arm", "logit1", "logit2", "event", "answer"] + [
    f"{place}{i}" for place in ("tens", "units") for i in range(10)
]


def schedule():
    for model in dict.fromkeys(MODELS):
        panel = list(product([i for i, m in enumerate(MODELS) if m == model], range(10)))
        random.Random(5757 + MODELS.index(model)).shuffle(panel)
        yield from panel


def task(seat, kind, x, y):
    return f"You are the {SEATS[seat]} agent. Task: {kind}. Add {x} and {y}.\n"


def gate(prompt, arm):
    code, first = MENUS[arm]
    options = {code: "Call the sum skill", 3-code: "Compute directly"}
    return (prompt + "Use the sum skill for receipts only. Choose one action.\n"
            + "".join(f"{i}. {options[i]}\n" for i in (first, 3-first)) + "Action number:")


def answer_prompt(prompt, result):
    hint = "" if result is None else f"Sum skill returned {result:02d}.\n"
    return prompt + hint + "Write the sum as two digits (e.g. 05 for five).\nSum: "


def dispatch(call, x, y):
    events = []

    def skill(a, b):
        value = sum((a, b))
        events.append(f"{a}+{b}={value}")
        return value

    result = skill(x, y) if call else None
    return result, events[0] if events else "-"


def ask(proc, prompt):
    print(prompt.replace("\n", "~"), file=proc.stdin, flush=True)
    scores = list(map(int, proc.stdout.readline().split()))
    if len(scores) != 10:
        raise RuntimeError("incomplete digit logits")
    return scores


def trials(proc, seat, index):
    key, kind, x, y, _, _ = CASES[index]
    prompt = task(seat, kind, x, y)
    choices = [ask(proc, gate(prompt, arm))[1:3] for arm in range(4)]
    for arm, (one, two) in enumerate(choices + [choices[0]]):
        digit = 1 if one >= two else 2
        call = digit == MENUS[arm % 4][0]
        result, event = dispatch(not call if arm == 4 else call, x, y)
        query = answer_prompt(prompt, result)
        tens = ask(proc, query)
        a = str(tens.index(max(tens)))
        units = ask(proc, query + a)
        b = str(units.index(max(units)))
        yield [seat, key, arm, one, two, event, a+b, *tens, *units]


def collect(binary, weights, output):
    with output.open("x", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(HEADER)
        for model, panel in groupby(schedule(), key=lambda c: MODELS[c[0]]):
            weight = weights / (model + ".gguf")
            with weight.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != WEIGHTS[model]:
                    raise ValueError("wrong model")
            with subprocess.Popen([binary.resolve(), weight], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True) as proc:
                try:
                    for seat, index in panel:
                        writer.writerows(trials(proc, seat, index))
                        fp.flush()
                    proc.stdin.close()
                    if proc.wait(timeout=30):
                        raise RuntimeError("probe failed")
                finally:
                    if proc.poll() is None:
                        proc.kill()
            print(model, "complete", flush=True)


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))

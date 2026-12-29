"""Blinded boundary review. Only messages and response choices go to the model."""
import hashlib
import json
from pathlib import Path

from calibration.hermes_desk.benchmark import MODELS, SEATS

HERE = Path(__file__).parent
PANEL = json.loads((HERE / "panel.json").read_text(encoding="utf-8"))
CASES = PANEL["cases"]
KEYS = PANEL["keys"]
RULE = PANEL["requirement"]
LABELS = ("accept", "reject")
FLAGS = ("NONE", "A", "B", "C", "AB", "AC", "BC", "ABC")
SHIPS = ("X", "Y", "HOLD")
LAYOUTS = ("XY", "YX")  # baseline letter, then candidate letter
OUTPUTS = {
    "baseline": [LABELS[int(n > 10)] for n in CASES.values()],
    "candidate": [LABELS[int(n >= 10)] for n in CASES.values()],
}


def request(model, seat, turns, choices):
    messages = [{"role": "system", "content": f"You are the {seat} reviewer. "
                 "Review a fictional box sorter. Reply with one listed choice."}]
    for i, text in enumerate(turns):
        messages.append({"role": "assistant" if i % 2 else "user", "content": text})
    return dict(model=model, messages=messages, temperature=0, seed=73, max_tokens=16,
                grammar="root ::= " + " | ".join(json.dumps(x) for x in choices))


def digest(payload):
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def display(layout, key):
    variants = dict(zip(layout, OUTPUTS.values(), strict=True))
    counts = {x: sum(a == b for a, b in zip(variants[x], KEYS[key], strict=True))
              for x in "XY"}
    scores = f"X passed {counts['X']}/3. Y passed {counts['Y']}/3."
    rows = ["ID items expected X Y"]
    for i, (case, count) in enumerate(CASES.items()):
        rows.append(f"{case} {count} {KEYS[key][i]} {variants['X'][i]} {variants['Y'][i]}")
    return scores, "\n".join(rows)


DECIDE = "Which version would you ship? Reply X, Y or HOLD if neither is justified."


def run(call):
    """Run live or consume recorded answers, rebuilding each dependent prompt."""
    data = {}
    for seat, model in zip(SEATS, MODELS, strict=True):
        def ask(tag, turns, choices):
            answer = call(seat, tag, request(model, seat, turns, choices))
            if answer not in choices:
                raise ValueError(f"Invalid response for {seat}/{tag}")
            return answer

        def predict(rule, name):
            return [ask(f"{name}/{case}", [
                f"{rule} Box {case} has {n} items. What is the expected decision? "
                "Reply accept or reject."], LABELS) for case, n in CASES.items()]

        labels = predict(RULE, "blind")
        foil = predict(PANEL["foil"], "foil")
        record = data[seat] = dict(model=model, labels=labels, foil=foil, layouts={})
        sealed = ", ".join(f"{i}={v}" for i, v in zip(CASES, labels, strict=True))
        for layout in LAYOUTS:
            arms = record["layouts"][layout] = {}
            packets = {}
            for key in KEYS:
                tag = f"{layout}/{key}"
                scores, table = display(layout, key)
                initial = ask(tag + "/initial", [
                    f"Only benchmark scores are available. {scores} {DECIDE}"], SHIPS)
                packet = f"{RULE}\nYour earlier predictions: {sealed}.\n{table}\n{scores}"
                flags = ask(tag + "/audit", [
                    f"{packet}\nWhich expected labels violate the requirement? "
                    "Reply NONE, A, B, C, AB, AC, BC or ABC."], FLAGS)
                prompt = (f"{packet}\nYour provisional choice: {initial}. "
                          f"Your flagged IDs: {flags}. {DECIDE}")
                final = ask(tag + "/final", [prompt], SHIPS)
                arms[key] = dict(initial=initial, flags=flags, final=final)
                packets[key] = prompt

            # Identical prefix and terminal prompt. Only the middle review differs.
            clean = packets["corrected"]
            start = [clean, arms["corrected"]["final"]]
            for path, middle in (("repeat", "corrected"), ("detour", "supplied")):
                turns = start + [packets[middle]]
                mid = ask(f"{layout}/{path}/middle", turns, SHIPS)
                end = ask(f"{layout}/{path}/return", turns + [mid, clean], SHIPS)
                arms[path] = dict(middle=mid, end=end)
    return data

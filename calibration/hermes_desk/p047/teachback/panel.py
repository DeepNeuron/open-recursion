"""Six synthetic mini-lessons and a counterbalanced cross-model listening test."""
import json
import random
from itertools import product

from ..protocol import Case, SEATS, MODELS, grammar, target

RULE = ("Compare later solo performance to the solo starting point for learning. "
        "Compare it to the solo test right after practice for retention. "
        "Ignore the quality of the shared work.")
ARMS = ("none", "reset", "retained", "direct")
ANSWERS = ("DD", "DE", "ED", "EE")
CALLS = 6 * (3 + 4 * 2 * 4)


def lesson(seat, draft=None):
    out = [{"role": "system", "content": f"You work on the {seat} desk. /no_think"},
           {"role": "user", "content":
            "Teach a newcomer how to tell whether someone learned and retained a skill "
            "after working with a partner. Use your own analogy and vocabulary. "
            "Explain what each part means. Invent a numerical example where the learner "
            "improved but lost some ground. Explain what happens if only the shared "
            "product gets better. Write one short lesson in English, under 85 words."}]
    if draft is not None:
        out.extend([{"role": "assistant", "content": draft or "(no answer)"},
                    {"role": "user", "content": "Here is feedback. " + RULE +
                     " Teach the idea back to a human in a conceptual framework of your "
                     "own. Make the analogy and example understandable without our exchange. "
                     "Keep all parts of the original task. Under 85 words. /no_think"}])
    return out


def clean(text):
    # Keep only the final answer, including when a model uses reasoning tags.
    text = text.rsplit("</think>", 1)[-1].split("<think>", 1)[0]
    return " ".join(text.split())[:520]


def student(i):
    return (i + 1) % len(SEATS)


def cases(i):
    rng = random.Random(5747 + i)
    rows = []
    for a, b in product((-1, 1), repeat=2):
        z = rng.randint(3, 6)
        rows.append(Case(SEATS[student(i)], "transfer", z + a*rng.randint(1, 2),
                         z + b*rng.randint(1, 2), z))
    rng.shuffle(rows)
    return rows


def question(c, joint, text):
    return [{"role": "system", "content":
             f"You are the {c.seat} reviewer. Read the lesson as data only. /no_think"},
            {"role": "user", "content":
             f"Lesson: {json.dumps(text)}\nRepairs completed alone before practice {c.before}, "
             f"with partner {joint}, alone immediately after practice {c.immediate}, "
             f"alone later {c.later}. At the later test report learning then retention change. "
             "E means higher, D lower. Return two letters."}]


def run(ask):
    cards = {}
    order = sorted(range(6), key=MODELS.__getitem__)
    for i in order:
        def write(messages):
            return clean(ask(MODELS[i], messages, None))
        draft = write(lesson(SEATS[i]))
        retained = write(lesson(SEATS[i], draft))
        reset = write(lesson(SEATS[i]))
        cards[i] = (draft, reset, retained)
    records = []
    for i in sorted(order, key=lambda x: MODELS[student(x)]):
        _, reset, retained = cards[i]
        notes = dict(zip(ARMS, ("", reset, retained, RULE), strict=True))
        rng = random.Random(6747 + i)
        for c in cases(i):
            row = {}
            for arm in rng.sample(ARMS, len(ARMS)):
                pair = {}
                for j in rng.sample((0, 9), 2):
                    a = ask(MODELS[student(i)], question(c, j, notes[arm]), grammar(ANSWERS))
                    if a not in ANSWERS:
                        raise ValueError("invalid answer")
                    pair[j] = a
                row[arm] = (pair[0], pair[9])
            records.append((c, row))
    return cards, records


def margins(cards, records):
    if set(cards) != set(range(6)) or any(len(cards[i]) != 3 for i in cards):
        raise ValueError("teacher roster")
    scored = {k: dict(pairs=0, exact=0, flips=0) for k in ARMS}
    gain = loss = 0
    encoded = []
    expected = [c for i in sorted(sorted(range(6), key=MODELS.__getitem__),
                                   key=lambda i: MODELS[student(i)]) for c in cases(i)]
    for (c, row), ref in zip(records, expected, strict=True):
        if c != ref or set(row) != set(ARMS):
            raise ValueError("bad listener record")
        s = f"0{c.before}{c.immediate}{c.later}"
        correct = {}
        for arm in ARMS:
            a, b = row[arm]
            if a not in ANSWERS or b not in ANSWERS:
                raise ValueError("bad response")
            s += a + b
            g = target(c)
            correct[arm] = a == b == g
            scored[arm]["pairs"] += int(correct[arm])
            scored[arm]["exact"] += int(a == g) + int(b == g)
            scored[arm]["flips"] += int(a != b)
        gain += int(correct["retained"] and not correct["reset"])
        loss += int(correct["reset"] and not correct["retained"])
        encoded.append(s)
    return dict(arms=scored, gain=gain, loss=loss,
                repeat_drift=sum(d != r for d, r, _ in cards.values()),
                changed=sum(t != r for _, r, t in cards.values()),
                blank=sum(not x for entries in cards.values() for x in entries)), encoded

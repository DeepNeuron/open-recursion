"""Masked operator translation. Only job() constructs model-visible input."""
import hashlib
from itertools import permutations, product
import json
from pathlib import Path

from ..benchmark import MODELS, SEATS

HERE = Path(__file__).resolve().parent
LABELS = "KLM"
MAPS = tuple(map("".join, permutations(LABELS)))
TASKS = tuple(product((False, True), MAPS))
PROBES = ((0, 1), (1, 3))  # 00 vs 01, then 01 vs 11
HELD = tuple((u, v) for u in range(4) for v in range(u+1, 4)
             if (u, v) not in PROBES)
GRAMMAR = "root ::= " + " | ".join(map(json.dumps, MAPS))


def signal(gate, word):
    x, y = divmod(word, 2)
    return (x & y, x | y, x ^ y)[gate]


def diff(gate, pair, inverted=False):
    mask = 3 if inverted else 0
    return int(signal(gate, pair[0] ^ mask) != signal(gate, pair[1] ^ mask))


def table(task, pairs):
    inverted, labels = task
    left = {g: tuple(diff(i, p) for p in pairs) for i, g in enumerate("AOX")}
    right = {g: tuple(diff(labels.index(g), p, inverted) for p in pairs) for g in LABELS}
    return left, right


def fits(answer, data):
    left, right = data
    return answer in MAPS and all(left[g] == right[k] for g, k in zip("AOX", answer))


def survivors(task, n):
    data = table(task, PROBES[:n])
    return [s for s in MAPS if fits(s, data)]


def digest(obj):
    return hashlib.sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def job(role, i, n):
    left, right = table(TASKS[i], PROBES[:n])

    def show(row):
        return " ".join(g + "=" + ("".join(map(str, bits)) or "?") for g, bits in row.items())

    prompt = (
        "Match old sensors A O X to new sensors K L M. Each bit tells whether a "
        "sensor separates a pair of cases. Read bits in the same order. "
        "Matching sensors must have identical bit strings. ? means no data.\n"
        f"Old: {show(left)}\nNew: {show(right)}\n"
        "Give the three new letters matching A then O then X. Use each once. "
        "Return only three letters."
    )
    messages = [dict(role="system", content=f"You are {role}, a sensor analyst."),
                dict(role="user", content=prompt)]
    meta = dict(id=f"{role}/{i}/{n}", model=MODELS[SEATS.index(role)],
                input=digest([messages, GRAMMAR]))
    return meta, messages


def schedule():
    for model in dict.fromkeys(MODELS):
        for role, assigned in zip(SEATS, MODELS, strict=True):
            if model == assigned:
                for i in range(len(TASKS)):
                    for n in range(3):
                        yield role, i, n

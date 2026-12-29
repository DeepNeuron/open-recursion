"""Public finite experiment. Observations, never the world index, reach a reader."""
from hashlib import sha256
from itertools import product

from calibration.hermes_desk.benchmark import MODELS, SEATS

WORLDS = tuple(product((1, 3), (1, 2)))
A, B, C, D = (2, 1), (1, 3), (2, 2), (2, 3)
PLANS = ((A,), (B,), (C,), (D,), (A, B))
LAWS = ("x+v", "x+v^2", "x^3+v", "x^3+v^2", "undetermined")
FORECAST = ("5", "7", "29", "31", "undetermined")
LABELS = ("(2,1)", "(1,3)", "(2,2)", "(2,3)", "(2,1) and (1,3)")


def read(world, state):
    p, q = world
    x, v = state
    return x**p + v**q


def trace(world, plan):
    return tuple(read(world, s) for s in plan)


def signals(plan):
    return sorted({trace(w, plan) for w in WORLDS})


def digit(item, rotation):
    return (item + rotation) % 5


def menu(items, rotation):
    return " | ".join(f"{digit(i, rotation)}: {items[i]}"
                      for i in sorted(range(5), key=lambda j: (j + 2*rotation) % 5))


def questions(seat, r):
    prefix = (f"You are {SEATS[seat]}. Force magnitude F(x,v) is exactly one of "
              "x+v, x+v^2, x^3+v, x^3+v^2. Exact data: F(0,1)=1, "
              "F(1,0)=1, F(1,1)=2.\n")
    end = "\nReply with one digit. Answer: "
    yield "copy", f"You are {SEATS[seat]}. Copy the digit {r}." + end
    for key, info in (("exact", "exact"), ("noise", "each possibly wrong by up to 1")):
        yield key, (prefix + f"New readings are {info}. Choose the fewest readings "
                    "guaranteed to distinguish all four laws. Options are (x,v).\n"
                    + menu(LABELS, r) + end)
    ask = "Which law is uniquely identified?\n" + menu(LAWS, r) + end
    yield "passive", prefix + ask
    for i, plan in enumerate(PLANS):
        for j, values in enumerate(signals(plan)):
            evidence = " ".join(f"F({x},{v})={y}." for (x, v), y in zip(plan, values))
            yield f"p{i}.{j}", prefix + "New exact data: " + evidence + "\n" + ask
    for j, (y,) in enumerate(signals((C,))):
        yield f"predict{j}", (prefix + f"New exact data: F(2,2)={y}. Predict F(3,2).\n"
                              + menu(FORECAST, (r + 2) % 5) + end)


def schedule():
    for model in dict.fromkeys(MODELS):
        for seat, weight in enumerate(MODELS):
            if weight == model:
                for r in range(5):
                    for name, prompt in questions(seat, r):
                        yield seat, r, name, prompt


def digest(msg):
    return sha256(msg.encode()).hexdigest()


def panel_hash():
    return digest(repr((MODELS, list(schedule()))))


HEADER = ["seat", "rotation", "task", "prompt_sha256", *[f"logit{i}" for i in range(10)]]

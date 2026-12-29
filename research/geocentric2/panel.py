"""Commit a private choice per role, then condition every arm on that same choice."""
from hashlib import sha256

from calibration.hermes_desk.benchmark import MODELS, SEATS

ARMS = ("plain", "one", "two", "four", "permuted")
HEADER = ["seat", "task", "width", "sha256", *(f"{a}{d}" for a in ARMS for d in range(3))]
SITES = "ABC"


def digest(text):
    return sha256(text.encode()).hexdigest()


def scene(s, i):
    a, x, y = SITES[i:] + SITES[:i]
    f = ("000", "111", "000")[i]
    p = ("011", "010", "110")[i]
    return (f"You are the {SEATS[s]} observer. A law is three bits ABC. "
            f"You know {a}={f[i]} exactly. Current candidates F={f}, P={p}. "
            f"Possible physical rules: {x}={y} or {x}<={y}. ")


def initial(s):
    for d in range(3):
        yield s, f"copy{d}", 3, f"You are the {SEATS[s]} observer. Copy digit {d}.| Answer: "
    for i in range(3):
        yield s, f"plan{i}", 3, (scene(s, i) + "Choose one exact measurement to distinguish "
                                 "F from P. 0=A, 1=B, 2=C.| Answer digit: ")


def audit(s, i, plan):
    x, y = SITES[(i+1) % 3], SITES[(i+2) % 3]
    base = scene(s, i) + f"Your plan measures {SITES[plan]}. No result yet. "
    for j, op in enumerate(("=", "<=")):
        for r in range(2):
            ask = (f"Under rule {x}{op}{y}, does your plan uniquely identify every "
                   f"law compatible with the rule and known bit? {r}=yes, {1-r}=no.")
            yield s, f"a{i}{j}{r}", 2, base + ask + "| Answer digit: "


def construct(s, i, plan):
    x, y = SITES[(i+1) % 3], SITES[(i+2) % 3]
    base = (scene(s, i) + f"Your plan measures {SITES[plan]}. No result yet. "
            f"Assume {x}<={y}. ")
    rival = "Consider a compatible law different from both F and P. "
    for site in SITES:
        yield s, f"bit{i}{site}", 2, base + rival + f"Give its bit {site}.| Bit: "
    for r in range(2):
        ask = f"Which candidate would give the same planned reading as that law? {r}=F, {1-r}=P."
        yield s, f"pair{i}{r}", 2, base + rival + ask + "| Answer digit: "
    ask = "Which extra site makes all compatible laws distinguishable? 0=A, 1=B, 2=C."
    yield s, f"add{i}", 3, base + ask + "| Answer digit: "


def follow(stage, s, choices):
    for i in range(3):
        yield from stage(s, i, choices[s, i])


def schedule_hash():
    # Bind all counterfactual branches before the first choice is known.
    rows = [row for s in range(6) for row in initial(s)]
    rows += [row for stage in (audit, construct) for s in range(6)
             for i in range(3) for plan in range(3) for row in stage(s, i, plan)]
    return digest(repr((MODELS, ARMS, rows)))


def digit(values, width):
    return max(range(width), key=values.__getitem__)

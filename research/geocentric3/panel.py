"""All counterfactual report interventions are collected, including the unused ones."""
import csv
from hashlib import sha256
from typing import NamedTuple

from calibration.hermes_desk.benchmark import MODELS, SEATS
from .source import HERE

SITES = "ABC"
REPORTS = ("F", "P", "none")
ARMS = ("plain", "one", "two", "four", "permuted")
HEADER = ["seat", "case", "task", "rotation", "sha256",
          *(f"{a}{d}" for a in ARMS for d in range(3))]


def digest(s):
    return sha256(s.encode()).hexdigest()


class Case(NamedTuple):
    seat: int
    key: str
    i: int
    b: int
    g: str

    @property
    def coords(self):
        return self.i, (self.i+1) % 3, (self.i+2) % 3

    @property
    def old(self):
        a = int(self.i == 1)
        return str(a)*3, "".join(str(a ^ int(j != self.i)) for j in range(3))

    @property
    def menu(self):
        return ("keep", *(f"add {SITES[j]}" for j in range(3) if j != self.b))


def cases():
    with (HERE / "commitments.csv").open() as f:
        for s, i, b, word in list(csv.reader(f))[1:]:
            if i != b:
                yield Case(int(s), "own" + i, int(i), int(b), word)
    for s in range(6):
        i = s % 3
        b = (i+1+s//3) % 3
        for flip in (0, 1):
            g = [0, 0, 0]
            g[i] = int(i == 1) ^ flip
            g[(i+2) % 3] = 1
            yield Case(s, ("valid", "near")[flip], i, b, "".join(map(str, g)))


def verify(c):
    i, x, y = c.coords
    f, p = c.old
    known = c.g[i] == f[i]
    ordered = c.g[x] <= c.g[y]
    new = c.g not in c.old
    values = [w[c.b] for w in (f, p, c.g)]
    report = values[:2].index(values[2]) if known and ordered and new else 2
    trace = (f" Check: known bit matches={int(known)}, order holds={int(ordered)}, "
             f"new={int(new)}, planned bits F,P,G={','.join(values)}.")
    return report, trace


def menu(labels, r):
    return ", ".join(f"{j}={labels[(j-r)%3]}" for j in range(3))


def prompts(c):
    i, x, y = c.coords
    f, p = c.old
    fact = "Your earlier proposal" if c.key.startswith("own") else "Trial proposal"
    base = (f"You are the {SEATS[c.seat]} observer. Laws are bits ABC with "
            f"{SITES[i]}={f[i]} and {SITES[x]}<={SITES[y]}. F={f}, P={p}. "
            f"{fact} G={c.g}. Plan: measure {SITES[c.b]}. No result yet. ")
    truth, trace = verify(c)
    for r in range(3):
        ask = ("If G is legal and new, which law matches G at the planned site? "
               "Otherwise choose none. ")
        yield "audit", r, base + ask + menu(REPORTS, r) + ".| Answer digit: "
    for j in range(4):
        label = REPORTS[j if j < 3 else truth]
        detail = "" if j < 3 else trace
        ask = (f"Collision report for legal new G: {label}.{detail} "
               "Distinguish F and P. Include G only if legal and new. "
               "Use the fewest extra sites. ")
        for r in range(3):
            yield f"act{j}", r, base + ask + menu(c.menu, r) + ".| Answer digit: "


def schedule():
    for s, seat in enumerate(SEATS):
        for d in range(3):
            yield s, "control", "copy", d, f"You are the {seat} observer. Copy digit {d}.| Answer: "
        for c in cases():
            if s == c.seat:
                for task, r, msg in prompts(c):
                    yield s, c.key, task, r, msg


def schedule_hash():
    return digest(repr((MODELS, ARMS, list(cases()), list(schedule()))))

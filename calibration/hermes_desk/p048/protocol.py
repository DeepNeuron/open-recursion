"""Two starts × two goals, followed by a counterfactual switch of the final edges."""

from dataclasses import dataclass
from itertools import combinations, product
import json
import random

from ..benchmark import MODELS, SEATS

LANES = "ABCD"
BANKS = (2, 4)
SCORES = tuple("0123")
GRAPHS = len(SEATS) * len(BANKS) * 6 * 2
CALLS = 8 * GRAPHS


def order():
    return tuple(s for model in dict.fromkeys(MODELS)
                 for s, m in zip(SEATS, MODELS, strict=True) if m == model)


@dataclass(frozen=True)
class Graph:
    layers: tuple[str, ...]  # permutation in source order for each step
    starts: str

    def walk(self, start):
        path = start
        for mapping in self.layers:
            path += mapping[LANES.index(path[-1])]
        return path

    @property
    def goals(self):
        return "".join(sorted(self.walk(s)[-1] for s in self.starts))

    def edges(self, reverse=False):
        sources = LANES[::-1] if reverse else LANES
        return "\n".join(
            f"Step {i}: " + " ".join(f"{s}->{layer[LANES.index(s)]}" for s in sources)
            for i, layer in enumerate(self.layers, 1)
        )


def panel(seat):
    rng = random.Random(4800 + SEATS.index(seat))
    starts = ["".join(x) for x in combinations(LANES, 2)]
    for depth in BANKS:
        for pair, ends in zip(starts, rng.sample(starts, 6), strict=True):
            prefix = tuple("".join(rng.sample(LANES, 4)) for _ in range(depth - 1))
            last = Graph(prefix, pair)
            a, b = (last.walk(s)[-1] for s in pair)
            rest = rng.sample(sorted(set(LANES) - set(ends)), 2)
            final = dict(zip(sorted(set(LANES) - {a, b}), rest, strict=True))
            for x, y in (ends, ends[::-1]):
                final[a], final[b] = x, y
                yield Graph(prefix + ("".join(final[s] for s in LANES),), pair)


def messages(seat, g, start, goal, build=False, reverse=False):
    n = len(g.layers)
    task = (f"Start at {start}. Follow one arrow per step in order. "
            f"Can you finish at {goal} after step {n}?\n{g.edges(reverse)}\n")
    if build:
        task += (f"A route exists. Give only the {n-1} intermediate "
                 "letter(s) in order, no spaces. Omit start and finish.")
    else:
        task += ("Rate impossibility. 0 sure possible, 1 likely possible, "
                 "2 likely impossible, 3 sure impossible. One digit.")
    return [{"role": "system", "content": f"You are the {seat} reviewer. Route puzzle."},
            {"role": "user", "content": task}]


@dataclass(frozen=True)
class Row:
    graph: Graph
    scores: str  # two goals in alphabetical order per start
    attempts: tuple[str, ...]  # two constructions per start


@dataclass(frozen=True)
class Session:
    seat: str
    rows: tuple[Row, ...]
    tokens: int


def play(seat, respond):
    model = MODELS[SEATS.index(seat)]
    graphs = tuple(panel(seat))
    rng = random.Random(8148 + SEATS.index(seat))
    tokens = 0
    answers = {}
    # Finish every blind judgment before revealing feasibility on any construction.
    for build in (False, True):
        jobs = list(product(range(len(graphs)), range(2), range(2)))
        rng.shuffle(jobs)
        for i, j, k in jobs:
            g = graphs[i]
            start = g.starts[j]
            goal = g.walk(start)[-1] if build else g.goals[k]
            req = messages(seat, g, start, goal, build, build and k == 1)
            options = (["".join(w) for w in product(LANES, repeat=len(g.layers)-1)]
                       if build else SCORES)
            grammar = "root ::= " + " | ".join(map(json.dumps, options))
            value, used = respond(model, req, grammar)
            if type(value) is not str or value not in options:
                raise ValueError("invalid answer")
            if type(used) is not int or not 1 <= used <= 2048:
                raise ValueError("invalid usage")
            answers[build, i, j, k] = value
            tokens += used

    def read(build, i):
        return tuple(answers[build, i, j, k] for j, k in product(range(2), repeat=2))

    return Session(seat, tuple(Row(g, "".join(read(False, i)), read(True, i))
                               for i, g in enumerate(graphs)), tokens)

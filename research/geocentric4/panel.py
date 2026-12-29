"""A role sees only the public transcript. Cache identical deterministic queries."""
from hashlib import sha256
from itertools import product

from calibration.hermes_desk.benchmark import MODELS, SEATS
from . import lab

ARMS = ("free", "typed", "free4", "typed4")
HEADER = ("seat", "layout", "history", "hash", *ARMS)
COPIES = lab.PROBES + lab.CLAIMS


def digest(s):
    return sha256(s.encode()).hexdigest()


def query(s, layout, trace):
    if layout == -1:
        word = COPIES[trace]
        msg = f"You are the {SEATS[s]} scientist. Copy exactly: {word}. Omit the period.|\nCommand:"
        return str(trace), word[0] + msg
    msg = lab.Lab(layout, 0, trace).public(SEATS[s])
    return lab.history(trace), ("c" if len(trace) == 2 else "p") + msg


def freeze():
    rows = []
    for s in range(6):
        rows += [query(s, -1, j) for j in range(7)]
        for layout in range(3):
            for n in range(3):
                for trace in product(product(range(3), range(2)), repeat=n):
                    rows.append(query(s, layout, trace))
    return digest(repr((MODELS, ARMS, rows)))


def decode(field, arm, phase):
    flag = field[:1]
    if len(flag) != 1 or flag not in ("g" if arm % 2 else "ent"):
        raise ValueError("termination")
    raw = bytes.fromhex(field[1:])
    if raw.hex() != field[1:] or b"\n" in raw:
        raise ValueError("first line")
    if arm % 2 and lab.parse(raw) not in (lab.PROBES if phase == "p" else lab.CLAIMS):
        raise ValueError("grammar")
    return b"" if flag == "t" else raw


def play(s, request):
    """Traverse real episodes. A forced first probe is a separate diagnostic."""
    cache = {}

    def get(layout, trace):
        label, prompt = query(s, layout, trace)
        key = layout, label
        if key not in cache:
            fields = request([str(s), str(layout), label, digest(prompt)], prompt)
            if len(fields) != len(ARMS):
                raise ValueError("readouts")
            cache[key] = tuple(decode(t, j, prompt[0]) for j, t in enumerate(fields))
        return cache[key]

    controls = [get(-1, j) for j in range(7)]
    episodes = {}
    for guided, layout, arm, world in product((False, True), range(3), range(4), range(4)):
        episodes[guided, layout, arm, world] = lab.run(
            layout, world, lambda tr: get(layout, tr)[arm], guided)
    return controls, episodes

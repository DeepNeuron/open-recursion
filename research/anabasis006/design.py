"""Design reset experiments from 005. No calls to the native instrument."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "anabasis005"
LETTERS = "ABC"
SETTINGS = tuple(product((64, 32), (-60, 0, 60)))
LAGS = (3, 4, 8, 16, 32, 64, 128, 256)
PANELS = {"none": (), "left": ("BC",), "right": ("CB",), "joint": ("BC", "CB")}


def words(n):
    return ["".join(x) for x in product(LETTERS, repeat=n)]


def trials(prefixes):
    return [p + "A"*n + "C" for n in LAGS for p in prefixes]


def canonical(data):
    return json.dumps(data, sort_keys=True, indent=2) + "\n"


def pinned(file, digest):
    src = (OLD / file).read_bytes()
    if sha256(src).hexdigest() != digest:
        raise ValueError("changed 005 input " + file)
    return json.loads(src)


def simulate(table, word):
    state = 0
    bits = []
    for x in word:
        b, state = table[state][LETTERS.index(x)]
        bits.append(str(b))
    return "".join(bits)


def archive():
    old = pinned("forecast.json", "b968007c09273bf2d0de49f0d42845df97c7f3eaaedf5026cebf0656ba37d11f")
    readings = pinned("observed.json", "c957415030a5805faa6c51589c2cead914f2da6e1bf72b16a782b32bb20a1ee5")
    ref = old["model"]["machine"]
    ws = words(5) + trials(PANELS["joint"])
    answers = [simulate(ref, w) for w in ws]
    if answers != old["shared_forecast"] or readings != {
            f"{width}/{e}": "".join(answers) for width, e in SETTINGS}:
        raise ValueError("archive disagreement")
    return ref


def cover(ref, prefixes):
    """Observer using reachable states. Price only experiments not already implied."""
    # The two distinct rows are reached at reset and after B. At most
    # three more transitions can be needed from those roots. Then try
    # each edge and read its destination with the row-separating symbol.
    distinguish = [x for x, p, q in zip(LETTERS, *ref, strict=True) if p[0] != q[0]]
    root = [x for x, (_, dest) in zip(LETTERS, ref[0], strict=True) if dest != 0]
    if len(root) != 1 or len(distinguish) != 1 or len(ref) != 2:
        raise ValueError("unexpected reference geometry")
    targets = {root[0] + path + distinguish[0] for path in words(5-len(ref)+1)}
    # If C reaches the initial state, it may be erased at the start.
    # Otherwise it gives a third root, so length five already suffices.
    known = set(trials(prefixes))
    known |= {w[1:] for w in known if w.startswith("C")}
    return sorted(targets - known)


def adversaries():
    """Build concrete competing tables without using the cover or its outputs.

    Pick three advances through successive states and one exceptional
    transition. Other transitions return to a representative with the
    required parity. A C reads the parity BEFORE a possible change.
    """
    for edges in product(range(3), repeat=4):
        labels = [0, 1]
        for symbol in edges[:3]:
            labels.append((labels[-1], 1-labels[-1], 0)[symbol])
        table = []
        for i, s in enumerate(labels):
            dest = [s, 1-s, 0]
            if 1 <= i <= 3:
                dest[edges[i-1]] = i+1
            if i == 4:
                dest[edges[-1]] ^= 1
            table.append(list(zip([0, 1, s], dest, strict=True)))
        yield table


def challenge(ref):
    """Search all affordable words against each table. Keep every shortest witness."""
    experiments = [w for n in range(1, 7) for w in words(n)]
    truth = {w: simulate(ref, w) for w in experiments + trials(PANELS["joint"])}
    needs = {k: set() for k in PANELS}
    rivals = {}
    for table in adversaries():
        diff = [w for w in experiments if simulate(table, w) != truth[w]]
        if len(diff) != 1 or len(diff[0]) != 6 or diff[0] in rivals:
            raise ValueError("failure of isolation")
        word = diff[0]
        rivals[word] = simulate(table, word)
        for name, prefixes in PANELS.items():
            if all(simulate(table, w) == truth[w] for w in trials(prefixes)):
                needs[name].add(word)
    return needs, rivals


def design():
    ref = archive()
    needs, rivals = challenge(ref)
    panels = {k: cover(ref, p) for k, p in PANELS.items()}
    if any(panels[k] != sorted(needs[k]) for k in panels):
        raise ValueError("upper and lower certificates disagree")
    if needs["left"] & needs["right"] != needs["joint"]:
        raise ValueError("private intersection disagrees with pooled solution")
    return dict(settings=SETTINGS, sizes={k: len(v) for k, v in panels.items()},
                saved={k: sorted(needs["none"] - v) for k, v in needs.items()},
                predictions={w: [simulate(ref, w), rivals[w]] for w in panels["joint"]})


if __name__ == "__main__":
    print(canonical(design()), end="")

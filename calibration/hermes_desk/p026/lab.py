"""Compile calibration aliases into menus of binary interventions."""
from functools import lru_cache
from itertools import combinations

from ..p025 import lab as old
from ..p021.protocol import digest


@lru_cache(maxsize=None)
def candidates(family):
    """One reference and at most three other distinct functions on the cube."""
    rows = old.panel(family, 0)
    valid = [e for e in old.FORMS if old.profile(e, rows)[0]]
    readings = [row for phase in old.PHASES for row in old.panel(family, phase)]
    target = "".join(y for _, y in readings)
    codes = {}
    for a, b in combinations(valid, 2):
        fitted = old.fit([("", a), ("", b)], rows)
        if len(fitted) == 2:
            key = "".join(old.predict(fitted, x) for x, _ in readings)
            codes.setdefault(key, (a, b))
    worlds = [target, *(k for k in codes if k != target)][:4]
    worlds.sort(key=lambda k: digest([family, k]))
    return tuple((codes[w], w) for w in worlds)


def experiments(family):
    """Keep the first implementation of each nonconstant split up to complement."""
    worlds = candidates(family)
    rows = [x for phase in old.PHASES for x, _ in old.panel(family, phase)]
    menu = {}
    for raw, labels in zip(rows, zip(*(w for _, w in worlds)), strict=True):
        for mask in ("XY", "XZ", "YZ", "W", "X", "Y", "Z"):
            bits = "".join(str(int(y in mask)) for y in labels)
            if len(set(bits)) > 1:
                key = min(bits, bits.translate(str.maketrans("01", "10")))
                menu.setdefault(key, (raw, mask, bits))
    return tuple(sorted(menu.values(), key=lambda e: digest([family, e])))


def panel():
    tasks = {}
    for family in old.BANKS:
        probes = experiments(family)
        # Two price sheets for identical hardware. Keep letters and worlds fixed.
        for rate in ("a", "b"):
            if family == "shutter" and rate == "b":
                continue
            name = f"{family}_{rate}"
            tasks[name] = {chr(65 + i): (1 + int(digest([name, i]), 16) % 7, *probe)
                           for i, probe in enumerate(probes)}
    return tasks


TASKS = panel()
# A physically distinct pair, with access restricted to calibration words.
LOCKED = {str(i): (1, x, "XZ", "".join(str(int(w[i] in "XZ"))
                                       for _, w in candidates("dawn")[:2]))
          for i, (x, _) in enumerate(old.panel("dawn", 0))}


def root(menu):
    return tuple(range(len(next(iter(menu.values()))[-1])))


def split(menu, state, action):
    bits = menu[action][-1]
    return tuple(tuple(i for i in state if bits[i] == b) for b in "01")


def available(menu, state):
    return [a for a in menu if all(split(menu, state, a))]

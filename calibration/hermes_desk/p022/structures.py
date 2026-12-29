"""PARALLAX-022 synthetic instruments. All strings are lookup tables, indexed from zero."""
from functools import lru_cache
from itertools import product
from operator import or_, xor

MONOIDS = {
    # preparation operation, binary operation, calibration (state, reading)
    "rotor": ("turn", "xor", ((0, 0),)),
    "flags": ("or", "or", ((1, 1), (2, 0))),
    "spins": ("xor", "xor", ((1, 1), (2, 1))),
    "fork": ("xor", "xor", ((1, 1),)),
    "jam": ("turn", "or", ((0, 0),)),
}
DIAGRAMS = {
    # f,g : L -> R and r : R -> L in the fine and reduced diagrams.
    "cycle": ("1230", "0321", "3012", "10", "10", "10"),
    "relay": ("1032", "2301", "0123", "10", "01", "10"),
    "switch": ("0123", "1230", "0123", "10", "01", "10"),
    "split": ("1230", "0321", "3012", "10", "01", "10"),
    "clash": ("0123", "0123", "0123", "10", "01", "01"),
}
CASES = (*MONOIDS, *DIAGRAMS)
UNIQUE = ("rotor", "flags", "spins", "cycle", "relay", "switch")
ORDERS = ("native", "renamed")
OPS = {"turn": lambda a, b: (a + b) % 4, "xor": xor, "or": or_}
# A displayed state i denotes the physical state at index i of its permutation.
LABELS = {"native": ("0123", "0123"), "renamed": ("2031", "1302")}


def at(table, i):
    return int(table[i])


@lru_cache(maxsize=None)
def instrument(case, order):
    left, right = LABELS[order]
    if case in MONOIDS:
        op, target, anchors = MONOIDS[case]
        rows = tuple("".join(str(left.index(str(OPS[op](int(i), int(j))))) for j in left)
                     for i in left)
        return dict(rows=rows, target=target, unit=left.index("0"),
                    anchors=tuple((left.index(str(i)), y) for i, y in anchors))
    edges = DIAGRAMS[case]
    maps = []
    for k, name in enumerate("fgr"):
        src, dst = (right, left) if k == 2 else (left, right)
        fine = "".join(str(dst.index(edges[k][int(i)])) for i in src)
        maps.append((name, fine, edges[k+3]))
    return dict(edges=tuple(maps), anchor=left.index("0"))


def witness(spec, code):
    """First failed public constraint. No enumeration, detector data or answer key."""
    n = 4 if "rows" in spec else 8
    if len(code) != n or set(code) - set("01"):
        raise ValueError("Bad bit map")
    for start in range(0, n, 4):
        if len(set(code[start:start+4])) < 2:
            return f"Map {1+start//4} is constant."
    if n == 4:
        if at(code, spec["unit"]) != 0:
            return f"The unit at {spec['unit']} must map to 0."
        for i, y in spec["anchors"]:
            if at(code, i) != y:
                return f"Calibration requires h({i})={y}."
        for i, j in product(range(4), repeat=2):
            k = at(spec["rows"][i], j)
            expected = OPS[spec["target"]](at(code, i), at(code, j))
            if at(code, k) != expected:
                return f"At {i},{j} the image h({k})={code[k]} differs from the combined bits {expected}."
    else:
        if at(code, spec["anchor"]) != 0:
            return f"Calibration requires L({spec['anchor']})=0."
        for name, fine, coarse in spec["edges"]:
            src, dst = (code[4:], code[:4]) if name == "r" else (code[:4], code[4:])
            for i in range(4):
                lhs, rhs = at(dst, at(fine, i)), at(coarse, at(src, i))
                if lhs != rhs:
                    return f"At edge {name}, input {i}, move then read gives {lhs}, read then move gives {rhs}."
    return None


@lru_cache(maxsize=None)
def solutions(case, order):
    spec = instrument(case, order)
    codes = map("".join, product("01", repeat=4 if case in MONOIDS else 8))
    return tuple(code for code in codes if witness(spec, code) is None)


def physical(code, order):
    return "".join(code[offset*4 + labels.index(str(i))]
                   for offset, labels in enumerate(LABELS[order][:len(code)//4])
                   for i in range(4))


# Synthetic detector model. Kept separate from candidate fitting and forecasts.
PREPARATIONS = ((2, 2, 2), (2, 0, 2), (2, 1, 0), (3, 2, 3),
                (0, 2, 2), (3, 3, 1), (0, 2, 3), (3, 3, 3))
PATHS = tuple((i, path) for path in ("frg", "grfr") for i in range(4))


def measurements(case):
    if case == "rotor":
        return tuple(sum(t) % 2 for t in PREPARATIONS)
    if case == "flags":
        return tuple(int(any(x & 1 for x in t)) for t in PREPARATIONS)
    if case == "spins":
        return tuple(sum(x.bit_count() for x in t) % 2 for t in PREPARATIONS)
    # Binary sensors at the end of the fine path, chosen before inference.
    detectors = {"cycle": ("0110", "1100"), "relay": ("0011", "1100"),
                 "switch": ("0101", "1010")}
    out = []
    for i, path in PATHS:
        for name in path:
            i = at(DIAGRAMS[case]["fgr".index(name)], i)
        out.append(at(detectors[case][len(path) % 2], i))
    return tuple(out)


def forecast(case, code):
    """Evaluate the submitted physical map using only the reduced operations."""
    if case in MONOIDS:
        combine = OPS[MONOIDS[case][1]]
        return tuple(combine(combine(at(code, i), at(code, j)), at(code, k))
                     for i, j, k in PREPARATIONS)
    out = []
    for i, path in PATHS:
        bit = at(code, i)
        for name in path:
            bit = at(DIAGRAMS[case][3+"fgr".index(name)], bit)
        out.append(bit)
    return tuple(out)


def fault(case):
    """Same calibration, but the detector flips on the last experimental run."""
    clean = measurements(case)
    return clean[:-1] + (1-clean[-1],)

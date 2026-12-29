"""Small finite constitutive laws. World labels and generator functions stay off prompt."""
from functools import lru_cache
from itertools import product
from operator import add, mul, sub

GRID = tuple(product((-1, 0, 1), repeat=3))
# The first six reserved states give three pairs with the same drive.
TEST = (8, 17, 3, 6, 9, 10, 1, 11, 12, 13, 16, 19, 21, 22, 26)
TRAIN = tuple(i for i in range(27) if i not in TEST)
DIRECT = TEST[:6]
PANELS = ("native", "rotated")
WORLDS = ("lag", "coupling", "gate", "energy", "sum_gate", "triple", "null", "alias", "omitted")
DISCOVERY = WORLDS[:6]
DETERMINATE = WORLDS[:7]
OPS = {"+": add, "-": sub, "*": mul}
ATOMS = ("A", "B", "C", "0")


def hidden(world, a, b, c):
    """Synthetic laws deliberately implemented separately from the proposal parser."""
    return {"lag": a-b, "coupling": b*c, "gate": (a-b)*c, "energy": a*a-b*b,
            "sum_gate": (a+b)*c, "triple": a*b*c, "null": 0}[world]


def drive(i):
    return (DIRECT.index(i)//2 - 1) if i in DIRECT else (i*7 + i//3) % 3 - 1


def visible(point, panel):
    a, b, c = point
    if panel == "native":
        return a, b, c
    if panel == "rotated":
        return c, a, b
    raise ValueError("Invalid panel")


def observations(world, panel):
    if world == "alias":
        # Two distinct extensions agree exactly where the first two sensors coincide.
        rows = [(i, a) for i, (a, b, _) in enumerate(GRID) if a == b]
    elif world == "omitted":
        # Identical input, opposite unobserved preparations.
        rows = [(i, z) for i in TRAIN[:6] for z in (-1, 1)]
    else:
        rows = [(i, hidden(world, *GRID[i])) for i in TRAIN]
    if panel == "rotated":
        rows.reverse()
    return [(drive(i), *visible(GRID[i], panel), drive(i)+r, r) for i, r in rows]


def inputs(panel):
    return [(drive(i), *visible(GRID[i], panel)) for i in DIRECT]


def parse(text):
    """Parse a bounded expression. Never execute model-supplied code."""
    def read(pos, depth):
        if pos >= len(text):
            raise ValueError("Incomplete expression")
        if text[pos] in ATOMS:
            return text[pos], pos+1
        if text[pos] != "(" or depth >= 2:
            raise ValueError("Invalid term")
        left, i = read(pos+1, depth+1)
        if i >= len(text) or text[i] not in OPS:
            raise ValueError("Missing operator")
        right, j = read(i+1, depth+1)
        if j >= len(text) or text[j] != ")":
            raise ValueError("Unclosed term")
        return (text[i], left, right), j+1

    node, end = read(0, 0)
    if end != len(text):
        raise ValueError("Extra input")
    return node


def value(node, point):
    if isinstance(node, str):
        return 0 if node == "0" else point[ATOMS.index(node)]
    op, left, right = node
    return OPS[op](value(left, point), value(right, point))


def signature(expr, panel):
    node = parse(expr)
    return tuple(value(node, visible(point, panel)) for point in GRID)


def variables(vector):
    """A coordinate matters iff an intervention on it alone can change the state."""
    return [name for j, name in enumerate(ATOMS[:3])
            if any(x != y and all(p[k] == q[k] for k in range(3) if k != j)
                   for p, x in zip(GRID, vector, strict=True)
                   for q, y in zip(GRID, vector, strict=True))]


@lru_cache(maxsize=1)
def catalogue():
    """Independent finite search baseline, collapsing equivalent functions."""
    terms = {a: signature(a, "native") for a in ATOMS}
    for _ in range(2):
        prev = list(terms.items())
        for (x, u), (y, v), (op, f) in product(prev, prev, OPS.items()):
            terms[f"({x}{op}{y})"] = tuple(map(f, u, v))
    return terms


@lru_cache(maxsize=None)
def matches(world, panel):
    rows = [(GRID.index((a, b, c)), r) for _, a, b, c, _, r in observations(world, panel)]
    return {vec for vec in set(catalogue().values()) if all(vec[i] == r for i, r in rows)}

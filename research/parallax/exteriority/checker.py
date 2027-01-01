"""Small exact solver for anonymous, partial Boolean response records."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Expansion:
    # A minimum completion. The extra patterns need not be individually forced.
    extra: tuple[str, ...]
    # Fresh profiles present in every explanation, allowing arbitrary budgets.
    forced: tuple[str, ...]
    # One minimum labeling of probes, in column order.
    labels: tuple[int, ...]


def fits(row: str, profile: str) -> bool:
    return all(a == "?" or a == b for a, b in zip(row, profile, strict=True))


def conflict(left: str, right: str) -> bool:
    return any({a, b} == {"0", "1"} for a, b in zip(left, right, strict=True))


def _color(neighbors: list[set[int]]) -> list[int]:
    """Minimum proper coloring by increasing budgets and backtracking."""
    order = sorted(range(len(neighbors)), key=lambda i: -len(neighbors[i]))
    colors: dict[int, int] = {}

    def assign(index: int, used: int, budget: int) -> bool:
        if index == len(order):
            return True
        row = order[index]
        blocked = {colors[s] for s in neighbors[row] if s in colors}
        # Unused colors are interchangeable. Try only the first new one.
        for color in range(min(used + 1, budget)):
            if color in blocked:
                continue
            colors[row] = color
            if assign(index + 1, max(used, color + 1), budget):
                return True
            del colors[row]
        return False

    for budget in range(len(order) + 1):
        if assign(0, 0, budget):
            return [colors[i] for i in range(len(order))]
    raise AssertionError("a distinct color for each vertex always works")


def discover(old: tuple[str, ...], rows: tuple[str, ...]) -> Expansion:
    """Build new profiles from the records alone. Exponential, for small examples."""
    if not old:
        raise ValueError("provide a nonempty catalogue to define the probe width")
    width = len(old[0])
    if not width or any(len(p) != width or set(p) - set("01") for p in old):
        raise ValueError("catalogue must contain equal-width binary profiles")
    if any(len(r) != width or set(r) - set("01?") for r in rows):
        raise ValueError("rows must match the catalogue width and use 0, 1 or ?")

    residual = sorted({r for r in rows if not any(fits(r, p) for p in old)})
    forced = tuple(r for r in residual if "?" not in r)
    # Row graph. A conflict prevents two records from sharing one profile.
    groups = _color([{j for j, s in enumerate(residual) if conflict(r, s)}
                     for r in residual])
    profiles = [["0"] * width for _ in set(groups)]
    for row, group in zip(residual, groups, strict=True):
        for p, bit in enumerate(row):
            if bit == "1":
                profiles[group][p] = "1"

    # Probe graph. Only a contrast within one old signature needs a new label.
    signatures = list(zip(*old, strict=True))
    edges = [set() for _ in range(width)]
    for p in range(width):
        for q in range(p):
            if signatures[p] == signatures[q] and any(
                {r[p], r[q]} == {"0", "1"} for r in residual
            ):
                edges[p].add(q)
                edges[q].add(p)
    return Expansion(tuple("".join(bits) for bits in profiles), forced, tuple(_color(edges)))


CYCLE = ("10???", "?10??", "??10?", "???10", "0???1")
OLD = ("00000", "11111")


if __name__ == "__main__":
    for name, rows in (
        ("intact", CYCLE),
        ("one observation withheld", ("1????", *CYCLE[1:])),
        ("all zeros withheld", tuple(r.replace("0", "?") for r in CYCLE)),
        ("one complete row", ("10100", *CYCLE[1:])),
    ):
        print(name, discover(OLD, rows))

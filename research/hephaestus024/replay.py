"""Blind order replay via interval feasibility, without comparison masks."""
from itertools import combinations, permutations, product
from pathlib import Path
import json


def patterns():
    return [(1, *tail) for tail in product((1, -1), repeat=3)]


def magnitude(row, world):
    # Count constructive and destructive taps directly.
    plus = sum(a == b for a, b in zip(row, world, strict=True))
    minus = sum(a == -b for a, b in zip(row, world, strict=True))
    return abs(plus - minus)


def feasible(order, levels, radius2):
    """Double all magnitudes. Greedily assign the faintest feasible readings."""
    floor = 0
    for port in order:
        nominal = 2*levels[port]
        floor = max(floor, nominal-radius2)
        if floor > nominal+radius2:
            return False
    return True


def decode(order, levels, radius2):
    return [i for i, row in enumerate(levels) if feasible(order, row, radius2)]


def panel(rows, radius2, losses):
    levels = [[magnitude(r, w) for r in rows] for w in patterns()]
    tested = ambiguous = impossible = 0
    counts = [0]*8
    first = None
    ports = range(len(rows))
    for lost in combinations(ports, losses):
        for order in permutations(p for p in ports if p not in lost):
            tested += 1
            candidates = decode(order, levels, radius2)
            if not candidates:
                impossible += 1
            elif len(candidates) > 1:
                ambiguous += 1
                if first is None:
                    first = dict(lost=lost, order=order, worlds=candidates)
            else:
                counts[candidates[0]] += 1
    return dict(tested=tested, impossible=impossible, ambiguous=ambiguous,
                decoded=counts, first_collision=first)


def attacks(rows):
    worlds = patterns()
    # Deliberately enumerate both row orientations, including singletons.
    full = [r for r in product((-1, 0, 1), repeat=4) if any(r)]
    left, right = worlds[:2]
    gaps = [abs(magnitude(r, left) - magnitude(r, right)) for r in full]
    # Midpoint magnitudes are a shared physically admissible vector at radius 1.
    assert max(gaps) == 2
    incoherent = {tuple(sum((x*y)**2 for x, y in zip(r, w)) for r in full)
                  for w in worlds}
    # An unknown sign reversal upstream of the taps on one input can
    # be exchanged for that input changing phase in the source.
    mimics = 0
    for i in range(4):
        faulty = [list(r) for r in rows]
        for r in faulty:
            r[i] *= -1
        for w in worlds:
            changed = list(w)
            changed[i] *= -1
            assert [magnitude(r, w) for r in faulty] == [
                magnitude(r, changed) for r in rows]
            mimics += 1
    return dict(orientation_rows=len(full), max_half_gap=max(gaps)//2,
                incoherent_images=len(incoherent), path_sign_mimics=mimics)


def report():
    plans = json.loads(Path(__file__).with_name("plans.json").read_text())
    results = {}
    for name, plan in plans.items():
        rows = plan["rows"]
        assert len(rows) == plan["ports"] == len(set(map(tuple, rows)))
        assert plan["taps"] == sum(bool(x) for r in rows for x in r)
        for losses in range(plan["loss"]+1):
            stats = panel(rows, plan["gap"]-1, losses)
            assert stats["ambiguous"] == 0 and min(stats["decoded"]) > 0
            results[f"{name}_loss{losses}"] = stats
    ideal = plans["ideal"]["rows"]
    protected = plans["protected"]["rows"]
    results["ideal_at_half"] = panel(ideal, 1, 0)
    results["two_losses"] = panel(protected, 1, 2)
    results["attacks"] = attacks(protected)
    return results


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))

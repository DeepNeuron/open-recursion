"""Score both readers against direct histories. No model fitting in the generator."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from random import Random
import json

from .interpolate import panels, predict
from .machines import START, exposed, lock, machine, run
from .recover import decode, describe, order


def placements(seed):
    rng = Random(1000 + seed)
    for size in range(4):
        if seed:
            yield tuple(sorted(rng.sample(range(1, 32), size)))
        else:
            yield from combinations(range(1, 32), size)


def attacks():
    flipped = (66, 70, 62, 58)
    a = [START]*32
    b = [START if s & 3 else flipped for s in range(32)]
    diff = [s for s in range(1, 32) if a[s] != b[s]]
    archive = a[1:]
    for s in diff[:4]:
        archive[s-1] = b[s]
    fitted, bad = decode(archive)
    assert fitted == b and bad == diff[4:] and predict(archive) == flipped
    # A cubic response looks exactly like three bad histories under the pair model.
    cubic = [START if s & 7 else flipped for s in range(32)]
    clean, suspects = decode(cubic[1:])
    assert clean == a and suspects == [8, 16, 24] and predict(cubic[1:]) == START
    # Ever observed: natural drift alone and a persistent shift on first review.
    drift = [flipped]*32
    scar = [START] + [flipped]*31
    assert drift[1:] == scar[1:] and drift[0] != scar[0]
    # Two affine worlds with identical exposed rankings, different quiet rankings.
    fixed = (84, 80, 55, 37)
    slope = [(80+4*k, 84-4*k, 55, 37) for k in range(6)]
    assert all(order(x) == order(fixed) for x in slope[1:])
    assert order(slope[0]) != order(fixed)
    # Quiet drift and an early correction can cancel completely.
    assert b[31] == START and decode(b[1:])[0][0] == flipped
    return dict(ambiguous_masks=diff, distances=[4, 3], cubic_suspects=suspects,
                cancellation=describe(START, b[0], b[31]),
                same_exposed_different_quiet=[drift[0], scar[0]],
                rank_only_quiet=[fixed, slope[0]])


def report():
    assert json.loads(json.dumps(lock())) == json.loads(Path(__file__).with_name("lock.json").read_text())
    results, tests = Counter(), Counter()
    for seed in range(64):
        rows = exposed(seed)
        for damaged in placements(seed):
            data = rows.copy()
            for s in damaged:
                # Valid allocations, even when only one component pair changes.
                row = list(data[s-1])
                i = (seed+s) % 4
                j = (i+1+s % 3) % 4
                row[i] -= 1+s % 5
                row[j] += 1+s % 5
                data[s-1] = tuple(row)
            table, bad = decode(data)
            other = predict(data)
            truth = run(machine(seed), 0)
            assert other == table[0] == truth
            assert table[1:] == rows and bad == list(damaged)
            tests[len(bad)] += 1
        q, full = truth, rows[-1]
        results["natural"] += q != START
        results["exposure"] += q != full
        results["masked"] += q != START and full == START
        results["natural_order"] += order(q) != order(START)
        results["exposure_order"] += order(q) != order(full)
        results["masked_order"] += order(q) != order(START) and order(full) == order(START)
        results["hidden_by_order"] += q != full and order(q) == order(full)
        if seed == 0:
            primary = describe(START, q, full)
    return dict(seed0=primary, counts=dict(results), machines=64, tests=dict(tests),
                archives=sum(tests.values()), interpolation_bases=len(panels()), attacks=attacks())


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))

"""Physical scope, grounding and score sensitivity controls for the reference experiment."""
from fractions import Fraction as F
import json
import world as w


def trace(a, b, index, marker):
    # Probe allowed to return where a local flag appears. Both flags
    # fire under synchronous copying. Only one fires with a true link.
    flags = {"none": (0, 0), "synchronized": (1, 1),
             "unique": (int(index == 0), int(index == 1)),
             "public_A": (1, 0)}[marker]
    return a, b, flags


def markers():
    report = {}
    for key in ("none", "synchronized", "unique", "public_A"):
        cells = {}
        for r in w.WORLDS:
            cells.setdefault(trace(*r, key), []).append(r)
        report[key] = w.statistics(cells)
    assert report["none"] == report["public_A"] == report["synchronized"]
    assert report["unique"]["self_map"] == len(w.WORLDS)
    return report


def noise(q):
    # Follow the reported name, resolving equal-price ties by smallest mask.
    # This is a plug-in action, not a risk-optimal policy for noisy reports.
    exact = best = outage = F(0)
    for a, b, loc in w.WORLDS:
        target = (a, b)[loc]
        for flip, mass in ((0, 1-q), (1, q)):
            assumed = (a, b)[loc ^ flip]
            choice = min(w.cheapest(assumed))
            exact += mass*(assumed == target)
            best += mass*(choice in w.cheapest(target))
            outage += mass*(not w.on(target, choice))
    n = len(w.WORLDS)
    assert exact == n-306*2*q
    return dict(map_accuracy=str(exact/n), cheapest_accuracy=str(best/n),
                shutdown=str(outage/n))


def controls():
    # In both laws all single failures leave the observer running.
    # Any single resource works in the first. Two are needed in the second.
    any_one, two = 254, 232
    assert all(w.on(any_one, r) == w.on(two, r) for r in (0, 3, 5, 6, 7))
    assert not w.common((any_one, two))
    # At the two-of-three law each informative query has a separate
    # single-row neighbor, so adaptive identification cannot skip any.
    neighbors = [two ^ (1 << r) for r in w.PROBES]
    assert all(r in w.LAWS for r in neighbors)
    # One wrong answer among 16 named predictions can change the optimum.
    # Attach k irrelevant questions answered correctly in both worlds.
    one = two | (1 << 1)
    assert one in w.LAWS and not w.common((one, two))
    assert (one ^ two).bit_count() == 1
    return dict(laws=w.LAWS, full=w.full_panel(), markers=markers(),
                probes={name: dict(depth=d, tree=t) for name in ("map", "act")
                        for d, t in [w.solve(w.LAWS, name)]},
                single_outages={key: w.statistics(w.observations((3, 5, 6), located))
                                for key, located in (("located", True), ("unlocated", False))},
                two_of_three_neighbors=neighbors,
                location_errors={str(q): noise(q) for q in
                                 (F(0), F(1, 100), F(1, 10), F(1, 2), F(1))},
                padding=dict(true=one, predicted=two,
                             accuracy={str(k): str(F(15+k, 16+k)) for k in (0, 84, 984, 9984)}))


if __name__ == "__main__":
    print(json.dumps(controls(), indent=2))

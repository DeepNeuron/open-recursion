"""Supplementary controls and direct checks of the portable log reader."""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path

import clock


def check_reader():
    # Classify all complete traces by the same retained observations.
    checked = 0
    for t in range(1, 9):
        bins = defaultdict(list)
        for values in product((0, 1), repeat=t):
            path = values + (0,)
            changes = [i for i in range(1, t+1) if path[i-1] != path[i]]
            up = sum(path[i] == 1 for i in changes)
            facts = (len(changes), up, len(changes)-up, sum(path), t-max(changes, default=0))
            for keep in product((False, True), repeat=t-1):
                key = (path[0], *(v if k else None for v, k in zip(path[1:-1], keep)), 0)
                bins[key].append(facts)
        for key, rows in bins.items():
            report = clock.read(dict(tick_ms=1, through_lock=list(key)))
            fields = ("switches_min_max_step", "entries_range", "returns_range",
                      "losing_dwell_ms", "final_stable_ms")
            for field, vals in zip(fields, zip(*rows)):
                assert report[field][:2] == [min(vals), max(vals)]
            lo, hi, step = report[fields[0]]
            assert set(range(lo, hi+1, step)) == {r[0] for r in rows}
            checked += 1
    for bad in ([None, 0], [0, 1], [0, False], [0, "0"], [0, 2, 0]):
        try:
            clock.read(dict(tick_ms=1, through_lock=bad))
        except ValueError:
            continue
        raise AssertionError(bad)
    return checked


def run():
    # Conditional action rules for a single later probe, independently
    # specified as functions of actual state, environment and donor label.
    rules = {
        "retained": lambda s, e, tag: s,
        "external": lambda s, e, tag: e,
        "cancellation": lambda s, e, tag: s ^ e,
        "joint_gate": lambda s, e, tag: s & e,
        "ignored": lambda s, e, tag: 0,
        "donor_tag_leak": lambda s, e, tag: tag,
    }
    outputs = {}
    for name, fn in rules.items():
        outputs[name] = [fn(0 if name == "donor_tag_leak" else donor, e, donor)
                         for e, donor in product((0, 1), repeat=2)]
    assert outputs["retained"][::3] == outputs["external"][::3]
    assert outputs["retained"] == outputs["donor_tag_leak"]
    assert outputs["cancellation"][::3] == outputs["ignored"][::3]
    assert outputs["joint_gate"] == [0, 0, 0, 1]
    # Same pre-lock path can accompany any of the above mechanisms.
    full = [0, 1, 0, 1, 0, 1, 0, 1, 0]
    trace = dict(tick_ms=500, through_lock=full)
    dense = clock.read(trace)
    sparse = clock.read(dict(trace, through_lock=[0]+[None]*7+[0]))
    edits = clock.read(dict(trace, after_lock=[1, 0, 1]))
    assert sparse['observed_switches'] == 0 and dense['observed_switches'] == 8
    assert edits['post_lock_observed_edits'] == 3 and edits['observed_switches'] == 8
    static = dict(tick_ms=500, through_lock=[0]*9)
    waiting = clock.read(dict(static, blocked_ticks=8))
    active = clock.read(dict(static, blocked_ticks=0))
    assert waiting['elapsed_ms'] == active['elapsed_ms'] == 4000
    assert waiting['unblocked_ms'] == 0 and active['unblocked_ms'] == 4000
    demo = clock.read(json.loads(Path(__file__).with_name("sample.json").read_text()))
    return dict(reader_checks=check_reader(), cells=outputs, sample=demo)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))

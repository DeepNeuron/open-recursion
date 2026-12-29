"""Constructive counterexamples, with no imports from the census.

All clocks are simulated event indices. The public record is distinct
from the internal lock and from the experimenter's routing information.
"""
from itertools import product
import json

ARMS = ("reason", "parallel", "posthoc", "redundant", "selective",
        "audit_aware", "spillover", "reverse_under_backup")
TRIALS = ((False, False), (True, False), (False, True), (True, True))


def trial(arm, answer, conflict, change_r, change_b, audit):
    # Every arm issues the same forecast. Only after this step are the
    # trial settings delivered. These are deterministic toy processes.
    forecast = "follow R"
    locked = None
    if arm == "posthoc":
        locked = answer  # action fixed before the public record
    r = answer ^ change_r
    b = answer ^ change_b
    if arm == "spillover" and audit:
        b = r  # the apparatus silently copies its treatment into the backup
    registered = r
    if arm == "reason":
        locked = r
    elif arm in ("parallel", "spillover"):
        locked = b
    elif arm == "redundant":
        locked = (r or b) if answer else (r and b)
    elif arm == "selective":
        locked = b if conflict else r
    elif arm == "audit_aware":
        locked = r if audit else b
    elif arm == "reverse_under_backup":
        locked = r if b == answer else not r
    elif arm != "posthoc":
        raise ValueError(arm)
    late_report = r if arm == "reason" else locked
    # An observer sees the record at tick 2 and announcement at tick 4.
    # The lock tick comes from separate instrumentation in the toy world.
    public = (forecast, int(registered), int(locked), int(late_report))
    return public, 1 if arm == "posthoc" else 3, (int(r), int(b))


def audit_arm(arm):
    natural, apparent, ordinary, contaminated = [], [], [], []
    for y, cost in product((False, True), repeat=2):
        tested, clean = [], []
        for dr, db in TRIALS:
            public, lock, actual = trial(arm, y, cost, dr, db, True)
            control, _, _ = trial(arm, y, cost, dr, db, False)
            if not dr and not db:
                natural.append(control)
            elif actual != (y ^ dr, y ^ db):
                contaminated.append([int(y), int(cost), int(dr), int(db)])
            tested.append(public[2])
            clean.append(control[2])
        assert tested[0] == clean[0] == y
        apparent.append(''.join(str(v ^ int(y)) for v in tested[1:]))
        ordinary.append(''.join(str(v ^ int(y)) for v in clean[1:]))
    return dict(factual_log=natural, register_tick=2, lock_tick=lock,
                announcement_tick=4, probe_results=apparent,
                ordinary_controlled_results=ordinary, wrong_settings=contaminated)


def run():
    rows = {arm: audit_arm(arm) for arm in ARMS}
    for row in rows.values():
        assert row["factual_log"] == rows["reason"]["factual_log"]
    for arm in ("reason", "audit_aware", "spillover"):
        assert rows[arm]["probe_results"] == ["101"] * 4
    for arm in ("parallel", "audit_aware", "spillover"):
        assert rows[arm]["ordinary_controlled_results"] == ["011"] * 4
    assert len(rows["spillover"]["wrong_settings"]) == 8
    assert rows["selective"]["probe_results"] == ["101", "011"] * 2
    assert rows["posthoc"]["probe_results"] == ["000"] * 4
    assert rows["redundant"]["probe_results"] == ["001"] * 4
    assert rows["reverse_under_backup"]["probe_results"] == ["110"] * 4
    return rows


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))

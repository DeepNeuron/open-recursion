"""Exploratory bounds when an enduring first-audit shift cannot be ruled out."""
import json

from .machines import exposed, START
from .recover import decode, moves, unavoidable


def analyze(rows, start=START):
    fitted, bad = decode(rows)
    q, full = fitted[0], fitted[-1]
    mode, minimum = unavoidable(rows, 3)
    return dict(mismatches=bad, most_frequent=mode,
                unavoidable_exposure_effects=minimum,
                moves_to_erase_natural=moves(q, start),
                moves_to_erase_net_exposure=moves(q, full))


def run():
    # Construct a sharp witness with no assumptions on the response law.
    cases = [analyze(exposed(i)) for i in range(64)]
    for i, case in enumerate(cases):
        quiet = case["most_frequent"]
        rows = exposed(i)
        wrong = [s for s, x in enumerate(rows) if x != quiet][:3]
        for s in wrong:
            rows[s] = quiet
        assert sum(x != quiet for x in rows) == case["unavoidable_exposure_effects"]
    values = [c["unavoidable_exposure_effects"] for c in cases]
    return dict(seed0=cases[0], minimum_across_machines=min(values),
                maximum_across_machines=max(values))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))

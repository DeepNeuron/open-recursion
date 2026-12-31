"""Discover the operators on diagnostics before opening the historical panel."""
from fractions import Fraction
import json

if __package__:
    from . import reader as r, bench
else:
    import reader as r
    import bench


def run():
    record = {}
    for rule in ("union", "parity"):
        cases = []
        for active in (3, 5, 6):
            def ask(x):
                return bench.response(rule, active, x)
            data = tuple((x, ask(x)) for x in (0, 1, 2, 4))
            old, before, after, probe = r.learn(3, data, ask)
            expected = tuple(ask(x) for x in range(8))
            table, = after
            if (old or probe != active or len(before) != 2 or after[table] != {expected}
                    or any(len(ws) != 1 for ws in before.values())):
                raise ValueError("calibration failure")
            mass = []
            for p in (Fraction(1, 2), Fraction(1, 4)):
                prior = r.probabilities(before, p)
                posterior = r.probabilities(after, p)
                if sum(t[3]*w for t, w in prior.items()) != p or posterior != {table: 1}:
                    raise ValueError("prior mismatch")
                mass.append(str(prior[table]))
            cases.append(dict(probe=probe, table=table, mass_before=mass))
        if len({case["table"] for case in cases}) != 1:
            raise ValueError("different repairs within a rule")
        record[rule] = cases
    for d in (0, 1, 2, 4):
        data = tuple((x, int(bool(d & x))) for x in (0, 1, 2, 4))
        old, before, after, probe = r.learn(3, data, None)
        if len(old) != 1 or before or after or probe is not None:
            raise ValueError("unnecessary revision")
    return record


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))

"""Post hoc sensitivity to changing evidence while holding the menu fixed."""
from collections import Counter
from itertools import product

from . import score


def diagnostic(answers):
    groups = list(product(range(6), range(5)))
    result = {}
    for prefix in ("p2.", "predict"):
        sizes = Counter(len({score.readout(answers, s, r, prefix+str(i))
                             for i in range(4)}) for s, r in groups)
        result[prefix] = [sizes[size] for size in range(1,5)]
    plans = [(score.readout(answers, s, r, "exact"),
              score.readout(answers, s, r, "noise")) for s, r in groups]
    result["same plan"] = sum(a == b for a, b in plans)
    result["both optimal"] = plans.count((score.design_key(0),score.design_key(1)))
    return result


if __name__ == "__main__":
    print(diagnostic(score.load(score.HERE / "observations.csv")[0]))

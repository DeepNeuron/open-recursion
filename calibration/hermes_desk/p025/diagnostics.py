"""Post hoc upper bound. Which proposal pools contained a transferable pair?"""
from itertools import combinations
import json

from . import benchmark, lab


def inspect(report):
    result = {}
    for case, books in report["proposals"].items():
        rows = sum((lab.panel(case, n) for n in lab.PHASES), ())
        result[case] = {}
        for arm, history in books.items():
            robust = [(role, e) for role, e in history if lab.profile(e, rows)[0]]
            good = [pair for pair in combinations(robust, 2)
                    if benchmark.evaluate(case, pair)["complete"]]
            result[case][arm] = dict(robust=robust, pairs=good)
    return result


if __name__ == "__main__":
    print(json.dumps(inspect(benchmark.score()), indent=2))

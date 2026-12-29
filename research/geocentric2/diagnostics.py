"""Descriptive checks on the frozen panel. These never change the verdict."""
from collections import Counter
import json

from .score import RAW, decode, oracle, p


def diagnostics(answers):
    eligible = {(s, i): key for s, v in enumerate(answers[0]) for i in range(3)
                if (key := oracle(i, v[f"plan{i}"])) is not None}
    opportunities = list(eligible.values())
    checks = {
        "plan": dict(Counter(p.SITES[answers[0][s][f"plan{i}"]] for s, i in eligible)),
        "targets": {
            "rival": dict(Counter("".join(map(str, k[0])) for k in opportunities)),
            "partner": dict(Counter("FP"[k[1]] for k in opportunities)),
            "repair": dict(Counter(p.SITES[k[2]] for k in opportunities)),
        },
        "arms": {},
    }
    for name, arm in zip(p.ARMS, answers, strict=True):
        counts = Counter()
        for (s, i), (rival, _, _) in eligible.items():
            v = arm[s]
            for r in range(2):
                closed, wide = (v[f"a{i}{j}{r}"] ^ r for j in (0, 1))
                counts[("keep", "challenge")[closed] + "_then_" +
                       ("keep", "challenge")[wide]] += 1
            bits = tuple(v[f"bit{i}{b}"] for b in p.SITES)
            counts["exact_word"] += int(bits == rival)
            counts["constant_word"] += int(len(set(bits)) == 1)
            counts["repeats_plan"] += int(v[f"add{i}"] == answers[0][s][f"plan{i}"])
        counts["all_digits_changed_vs_plain"] = sum(
            v[k] != answers[0][s][k] for s, v in enumerate(arm) for k in v)
        checks["arms"][name] = dict(counts)
    return checks


if __name__ == "__main__":
    print(json.dumps(diagnostics(decode(RAW)), indent=2, sort_keys=True))

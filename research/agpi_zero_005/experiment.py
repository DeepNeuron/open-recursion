"""Blind assessment of the archived 004 dialogues. Answers stay in the scorer."""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from memory import assess, diagnose

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "agpi_zero_004"))
from measure import TARGET, tables, trial  # noqa: E402

REFERENCE = f"{TARGET:032b}"[::-1]


def observe(t, sites):
    trace = []
    trial(t, 2, sites, trace=trace)
    guesses = "".join(str(q >> (i-1)) for i, q, _ in trace[:32])
    replies = "".join("1" if r else "0" for _, _, r in trace)
    return guesses, replies


def panel(t, f):
    counts = Counter()
    for sites in combinations(range(1, 35), f):
        g, r = observe(t, sites)
        d, costs, cut = assess(g, r)
        if tuple(diagnose(d, r, REFERENCE)) != sites:
            raise ValueError("diagnosis mismatch")
        if (r[-2:] == "11") != (f == 0):
            raise ValueError("flag mismatch")
        counts[f"prefix_{cut}"] += 1
        counts["cases"] += 1
        counts["kept"] += cut
        counts["unsafe"] += sum(a != b for a, b in zip(d[:cut], REFERENCE))
        counts["draft_wrong_bits"] += sum(a != b for a, b in zip(d, REFERENCE))
        counts["draft_wrong_words"] += d != REFERENCE
        counts["discard_on_flag_kept"] += 32 if r[-2:] == "11" else 0
    return counts


def summarize(data, weights):
    result = {}
    for f in range(3):
        total = Counter()
        for t, weight in weights.items():
            for k, v in data[t][f].items():
                total[k] += weight*v
        result[f] = total
    return result


def measure():
    archive = tables()
    data = {t: [panel(t, f) for f in range(3)] for t in sorted(set(archive))}
    g, r = observe("01100110100101101001011010011001", (32, 33, 34))
    d, _, cut = assess(g, r)
    return dict(fits=summarize(data, Counter(archive)),
                distinct=summarize(data, dict.fromkeys(data, 1)),
                triple=dict(guesses=g, replies=r, retained=d[:cut], reference=REFERENCE,
                            conditional_false=diagnose(d, r, REFERENCE)))


if __name__ == "__main__":
    print(json.dumps(measure(), sort_keys=True, separators=(",", ":")))

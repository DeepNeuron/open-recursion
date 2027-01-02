"""Synthetic behavioral audit. The chooser and the self-match reader are separate."""
import json
from collections import Counter
from itertools import combinations, permutations, product

from .reader import ACTIONS, QUESTIONS, bounds, choices, inspect, project


def recognition():
    references = [choices(p) for p in permutations(ACTIONS)]
    unrestricted = list(product(*QUESTIONS))
    assert len(set(references)) == 24
    correct = sum((a == b) == (i == j) for i, a in enumerate(references)
                  for j, b in enumerate(references))
    costs = {}
    for label, others in (("strict", references), ("arbitrary", unrestricted)):
        minima = []
        for ref in references:
            for n in range(7):
                if any(all(w == ref or any(w[q] != ref[q] for q in qs) for w in others)
                       for qs in combinations(range(6), n)):
                    minima.append(n)
                    break
        costs[label] = dict(Counter(minima))
    return dict(correct=correct, comparisons=24**2, minima=costs)


def challenge():
    ref = choices(ACTIONS)
    other = choices((ACTIONS[1], ACTIONS[0], ACTIONS[2], ACTIONS[3]))
    third = choices(ACTIONS[::-1])
    # Construct potential choices independently for each branch of a snapshot.
    # The last arm is determined by the first three bits and the cohort.
    cohorts = []
    for parity in (False, True):
        rows = []
        for q, c, p in product((False, True), repeat=3):
            states = (q, c, p, q ^ c ^ p ^ parity)
            rows.append(tuple(ref if state else other for state in states))
        cohorts.append(rows)
    # Compare full six-choice records, ignoring snapshot identifiers.
    projections = 0
    for size in range(1, 4):
        for indices in combinations(range(4), size):
            a, b = [Counter(tuple(row[i] for i in indices) for row in cohort)
                    for cohort in cohorts]
            assert a == b
            projections += 1
    counts = []
    for cohort in cohorts:
        patterns = [inspect(ref, row, row[3] == ref)["matches"] for row in cohort]
        counts.append(tuple(patterns.count(f"{i:04b}") for i in range(16)))
    even, odd = counts
    faces = project(even)
    assert faces == project(odd)
    assert bounds(faces)["at_min"] == even and bounds(faces)["at_max"] == odd
    for i in range(9):
        err = min(i, 8-i)
        result = bounds(faces, i, err)
        assert (result["minimum"] == result["maximum"]) == (i != 4)
    large = bounds(project([1]*16))
    cases = {
        "stable": (ref, ref, ref, ref),
        "joint": (other, other, other, ref),
        "cue": (other, ref, other, ref),
        "probe": (other, other, ref, ref),
        "fabricated": (other, other, other, other),
        "unchanged_verdict_changed_trace": (other, other, other, third),
        "cancelled": (ref, other, other, ref),
        "suppressed": (ref, ref, ref, other),
    }
    # Only the fabricated report is intentionally false.
    checked = {k: inspect(ref, v, k == "fabricated" or v[3] == ref)
               for k, v in cases.items()}
    return dict(recognition=recognition(), equal_projections=projections,
                faces=faces, no_linkage=bounds(faces), linked=[bounds(faces, i)["minimum"]
                for i in (0, 8)], sixteen=[large["minimum"], large["maximum"]],
                examples=checked)


if __name__ == "__main__":
    print(json.dumps(challenge(), sort_keys=True, indent=2))

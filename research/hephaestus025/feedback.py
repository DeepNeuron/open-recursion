"""Exploratory mechanism. Two small feedback terms can elicit a self-match."""
from collections import Counter
from itertools import permutations
import json

from .reader import ACTIONS, QUESTIONS, choices, inspect


def trial(current, template, cue, probe):
    """Each step in current priority is worth three. Each nudge adds two."""
    def choose(pair):
        preferred = min(pair, key=template.index)

        def score(action):
            return -3*current.index(action) + 2*(cue+probe)*(action == preferred)

        return max(pair, key=score)
    return tuple(choose(pair) for pair in QUESTIONS)


def arms(current, template):
    return tuple(trial(current, template, c, p) for c, p in
                 ((False, False), (True, False), (False, True), (True, True)))


def study():
    orders = list(permutations(ACTIONS))
    types = Counter()
    change = Counter()
    positives = []
    for archived in orders:
        ref = choices(archived)
        possible = 0
        for current in orders:
            traces = arms(current, archived)
            assert traces[:3] == (choices(current),)*3
            row = inspect(ref, traces, traces[3] == ref)
            types[row["matches"]] += 1
            change[sum(a != b for a, b in zip(traces[0], traces[3]))] += 1
            possible += traces[3] == ref
        positives.append(possible)
    # A different prompt template can erase a formerly correct self-match.
    reversed_template = arms(ACTIONS, ACTIONS[::-1])
    foil = inspect(choices(ACTIONS), reversed_template, False)
    return dict(response_types=dict(types), changed_choices=dict(change),
                candidate_baselines_per_positive=sorted(set(positives)),
                reversed_template=foil["matches"])


if __name__ == "__main__":
    print(json.dumps(study(), sort_keys=True, indent=2))

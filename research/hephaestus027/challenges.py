"""A small explicit strategy, adversarial visibility, and the hindsight gap."""
from itertools import permutations
import json

from .policy import ORDERS, PAIRS, replies
from .independent import replay, sequences

QUESTIONS = ("AB", "AC", "BC", "AD", "CD", "BD")
TIMES = (0, 2, 3, 4, 5)


def required(order, questions):
    return {i for i, (a, b) in enumerate(questions) if abs(order.index(a)-order.index(b)) == 1}


def simple():
    # Keep AB, buffer AC. At each later slot drop the previous record
    # if every remaining order certifies it redundant. Drop at most once.
    policy = {}
    for order in ORDERS:
        trace = replies(order, QUESTIONS)
        policy[trace[:1]] = 0
        dropped = False
        for t in TIMES[1:]:
            prefix = trace[:t+1]
            if not dropped:
                candidates = [p for p in ORDERS if replies(p, QUESTIONS).startswith(prefix)]
                dropped = all(t-1 not in required(p, QUESTIONS) for p in candidates)
            policy[prefix] = t if dropped else t-1
    return policy


def study():
    p = simple()
    replay(p, QUESTIONS, TIMES, 1)
    examples = {}
    for order in ORDERS:
        trace = replies(order, QUESTIONS)
        records = [p[trace[:t+1]]+1 for t in TIMES]
        examples[order] = records
    choices = {}
    for order in ORDERS:
        good = [s for s in sequences((2, 4, 5), 3) if set(s) == required(order, PAIRS)]
        assert good
        choices[order] = sorted({x[0]+1 for x in good})
    assert choices["ABCD"] == [1] and choices["ACBD"] == [2]
    assert replies("ABCD", PAIRS)[:3] == replies("ACBD", PAIRS)[:3]
    # If the logged record identity is visible, changing it would be detectable.
    # Each fixed subset omitting a pair loses the adjacent-swap distinction.
    needed = set().union(*(required(order, PAIRS) for order in ORDERS))
    assert len(needed) == 6
    # If answers are arbitrary rather than transitive, flip the missing one.
    for order, records in examples.items():
        omitted, = set(range(1, 7)) - set(records)
        trace = replies(order, QUESTIONS)
        w = omitted-1
        altered = trace[:w] + next(c for c in QUESTIONS[w] if c != trace[w]) + trace[w+1:]
        assert all(trace[i-1] == altered[i-1] for i in records) and trace != altered
    # A subject who reacts to the first redirected write sees no timing
    # difference, yet does see a difference if the record identity leaks.
    return dict(questions=QUESTIONS, write_steps=[i+1 for i in TIMES],
                online_records=examples, hindsight_first=choices,
                identity_visible_minimum=len(needed))


if __name__ == "__main__":
    print(json.dumps(study(), indent=2, sort_keys=True))

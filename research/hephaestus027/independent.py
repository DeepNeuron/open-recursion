"""Feasibility by intersecting sets of legal write sequences, without adjacency."""
from functools import lru_cache
from itertools import permutations

ORDERINGS = list(permutations("ABCD"))


@lru_cache(None)
def sequences(times, delay):
    return tuple(p for p in permutations(range(6), len(times))
                 if all(0 <= t-i <= delay for t, i in zip(times, p)))


def oracle(questions):
    # Independently enumerate which complete answer vectors remain
    # consistent with each subset of stored, labeled decisions.
    answers = []
    for order in ORDERINGS:
        pref = {x: i for i, x in enumerate(order)}
        answers.append(tuple(pair[int(pref[pair[0]] > pref[pair[1]])] for pair in questions))

    @lru_cache(None)
    def distinguishes(indices):
        labels = [tuple(a[i] for i in indices) for a in answers]
        return [labels.count(label) == 1 for label in labels]

    def check(times, delay):
        feasible = [set() for _ in answers]
        for p in sequences(times, delay):
            for i, unique in enumerate(distinguishes(tuple(sorted(p)))):
                if unique:
                    feasible[i].add(p)
        if not all(feasible):
            return False, False
        # Roll back the last decision. Within an information set, the
        # whole surviving write prefix must be available to every member.
        for j in reversed(range(len(times))):
            common = {}
            observed = [a[:times[j]+1] for a in answers]
            for key, options in zip(observed, feasible):
                if key in common:
                    common[key] &= options
                else:
                    common[key] = options.copy()
            if not all(common.values()):
                return True, False
            feasible = [{p[:-1] for p in common[key]} for key in observed]
        return True, True
    return check


def replay(policy, questions, times, delay):
    for order in ORDERINGS:
        trace = "".join(next(x for x in order if x in q) for q in questions)
        records = [policy[trace[:t+1]] for t in times]
        assert all(0 <= t-i <= delay for t, i in zip(times, records))
        assert len(set(records)) == len(times)
        survivors = [other for other in ORDERINGS
                     if all(next(x for x in other if x in questions[i]) == trace[i]
                            for i in records)]
        assert survivors == [order]

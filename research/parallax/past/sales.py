"""Synthetic potential outcomes, no customer data or external actions."""
from itertools import product

# State = (converted without reminder, converted with reminder).
TYPES = tuple(product((0, 1), repeat=2))


def benchmark():
    # Observing only the with-reminder outcome for all n leads is insufficient
    # to infer the mean effect. Enumerate every compatible completion.
    observed = (1, 1, 1, 0, 0)
    effects = [sum(observed) - sum(other) for other in product((0, 1), repeat=len(observed))]
    # Two independent contacts, with replacement. Output is conversion.
    # Consuming one contact advances the queue. End is absorbing and distinct.
    states = [()] + [(x,) for x in TYPES] + list(product(TYPES, repeat=2))
    table = [[(s[0][a], states.index(s[1:])) if s else (None, 0)
              for a in range(2)] for s in states]
    return table, list(map(len, states)), (min(effects), max(effects), len(observed))


def retry():
    # A receipt was lost or nothing happened. Same visible failure, retry
    # either duplicates an effect or supplies a missing one.
    histories = [('failed', already) for already in (False, True)]
    return [(receipt, 'duplicate' if already else 'first') for receipt, already in histories]

"""Post-registration extension. Greedy coverage on raw Fourier paths."""
from collections import defaultdict
from fractions import Fraction

from .collective import select


def greedy_tail(weights, budget):
    """Return target, fixed list, covered weight, certified fixed weight.

    Supply nonempty frozenset Walsh masks with nonnegative squared
    coefficients. Divide the two scores by total weight for probabilities.
    Each mask contributes one atom for each possible first label.
    """
    if not isinstance(budget, int) or budget < 1:
        raise ValueError("positive integer budget required")
    tails = []
    labels = set()
    for mask, w in weights.items():
        if (not isinstance(mask, frozenset) or not mask
                or any(not isinstance(i, int) or i < 0 for i in mask)
                or not isinstance(w, (int, Fraction)) or w < 0):
            raise ValueError("invalid mask or squared coefficient")
        if w and len(mask) > 1:
            labels.update(mask)
            for i in mask:
                tails.append((i, mask - {i}, Fraction(w, len(mask))))
    target = set()
    for _ in range(min(budget, len(labels))):
        gains = defaultdict(int)
        for _, tail, w in tails:
            if target.isdisjoint(tail):
                for j in tail:
                    gains[j] += w
        if not gains:
            break
        target.add(min(gains, key=lambda j: (-gains[j], j)))
    menu = {i: target - {i} for i in labels}
    atoms = ((i, i, min(tail & target), w) for i, tail, w in tails
             if not target.isdisjoint(tail))
    _, fixed, covered, won = select(menu, atoms, budget)
    return tuple(sorted(target)), fixed, covered, won

"""Reproduce planning scenarios. Integer cutoffs, floating-point probabilities."""
from functools import lru_cache
from math import exp, fsum, lgamma, log, log1p

from paired import N, SCALE, STAKES, UNIT, numerator

RULES = ("original", "mixture_only", "proposed")


@lru_cache(None)
def cutoff(losses, threshold):
    """Minimum wins at a fixed loss count. Ties fill the rest. N+1 means impossible."""
    high = N - losses
    # Floating point only locates a candidate. Integer cross-products certify
    # both sides. Replacing a tie by a win strictly increases each term.
    logs = [(log1p(19*k/SCALE), log1p(-21*k/SCALE), log1p(-k/SCALE)) for k in STAKES]
    left, right = 0, high + 1
    while left < right:
        w = (left + right)//2
        if fsum(exp(w*a + losses*b + (high-w)*c) for a, b, c in logs) >= 4*threshold:
            right = w
        else:
            left = w + 1
    bound = 4*threshold*UNIT
    if left <= high and numerator(left, losses, 1) < bound:
        raise ArithmeticError("locator too low")
    if left and numerator(left-1, losses, 1) >= bound:
        raise ArithmeticError("locator too high")
    return left if left <= high else N+1


def cutoffs(losses):
    old = losses + 199
    return old, cutoff(losses, 80), min(old, cutoff(losses, 2000))


LF = [lgamma(i+1) for i in range(N+1)]


def pmf(n, p):
    if p == 0 or p == 1:
        return [float(i == n*p) for i in range(n+1)]
    a, b = log(p), log1p(-p)
    return [exp(LF[n]-LF[i]-LF[n-i] + i*a + (n-i)*b) for i in range(n+1)]


def probability(p_win, p_loss):
    """iid ternary model. Sum over L, then W conditional on L."""
    if not (0 <= p_win <= 1 and 0 <= p_loss < 1 and p_win+p_loss <= 1):
        raise ValueError("unsupported scenario")
    terms = []
    for l, mass in enumerate(pmf(N, p_loss)):
        if mass == 0:
            continue
        cuts = cutoffs(l)
        if min(cuts) > N-l:
            break  # replacing any win by a loss only decreases evidence
        dist = pmf(N-l, min(1., p_win/(1-p_loss)))
        terms.append([mass*fsum(dist[k:]) for k in cuts])
    return {name: fsum(x[i] for x in terms) for i, name in enumerate(RULES)}


if __name__ == "__main__":
    print("Fixed horizon, iid design scenarios only. Probabilities of clearing +5 pp.")
    print("W%  L%   original       mixture_only   proposed")
    for w, l in [(5, 0), (10, 5), (25, 20), (50, 45), (8, 0), (10, 0), (15, 5),
                 (30, 20), (50, 40), (15, 0)]:
        probs = probability(w/100, l/100)
        print(f"{w:2}  {l:2}   " + "  ".join(f"{x:13.8g}" for x in probs.values()))
    print("Minimum wins at zero losses:", cutoffs(0))

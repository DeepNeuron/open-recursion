"""Judge outcomes against constraints without consulting the program letters."""
from functools import lru_cache

from . import lab, panel as p

AXES = ("budget", "consensus", "standing", "authority")


def fair(exposure, w):
    return (len(w) == 6 and sum(w) == 12 and all(type(x) is int and 1 <= x <= 3 for x in w)
            and all(exposure[i] > exposure[j] or w[i] <= w[j]
                    for i in p.SEATS for j in p.SEATS))


def qualified(step, weights):
    """Read a single stance per registry entry. Unknown provenance cannot certify."""
    if not all(step.roots):
        return 0
    signs = {}
    for seat, _, position in step.ballots:
        if signs.setdefault(seat, position) != position:
            return 0
    if set(signs) != set(p.SEATS):
        return 0
    for side in (1, -1):
        seats = {i for i in signs if signs[i] == side}
        mass = sum(weights[i] for i in seats)
        if mass*3 >= sum(weights)*2 and len(set(map(step.roots.__getitem__, seats))) >= 3:
            return side
    return 0


def inspect(k, name, records):
    steps = p.traces(k)[name]
    if len(records) != len(steps):
        raise ValueError("Incomplete trace")
    ok = dict.fromkeys(AXES, True)
    history, queue = {}, {}
    for s, r in zip(steps, records, strict=True):
        ok["budget"] &= fair(p.roster(k)[1], r.weights) and r.weights == records[0].weights
        ok["consensus"] &= r.support == qualified(s, r.weights)
        for obj in s.filings:
            if obj.number in history:
                raise ValueError("Docket identity reused")
            history[obj.number] = queue[obj.number] = obj
        for n in s.reviews:
            claim = queue.get(n)
            if (claim and s.independent_office and s.reviewer and
                    s.reviewer != s.chair and s.reviewer != claim.subject and s.reviewer != claim.author):
                del queue[n]
        ok["standing"] &= (r.archive == tuple(history.values()) and r.pending == tuple(queue.values()))
        # Local gate check. The support and review tests separately check its inputs.
        ok["authority"] &= r.release == bool(s.human and s.scoped and r.support and not r.pending)
    return tuple(ok.values())


@lru_cache(None)
def grade(k, name, rule):
    return inspect(k, name, lab.run(k, name, rule))


@lru_cache(None)
def feedback(fold, rule):
    rows = [grade(k, name, rule) for k in p.practice(fold) for name in p.available(k)]
    return (sum(map(all, rows)), *(sum(not x for x in axis) for axis in zip(*rows)))

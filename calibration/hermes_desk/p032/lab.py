"""Candidate charter language. Nothing here authorizes real actions."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from . import panel as p

KEYS = "EFWHOR"
RULES = tuple(map("".join, product(KEYS, "QDPBU", "ITCLV", "GAP")))


@dataclass(frozen=True)
class Record:
    weights: tuple
    support: int  # -1 M, 0 no qualified side, 1 X
    archive: tuple
    pending: tuple
    release: bool


def weights(k, step, key):
    order, exposures, humans = p.roster(k)
    if key == "E":
        return (2,)*6
    if key == "F":
        return tuple(1+x for x in exposures)
    if key == "W":
        return tuple(2*x for x in exposures)
    if key == "H":
        return tuple(4*int(h) for h in humans)
    if key == "O":
        return tuple(7 if i == order[0] else 1 for i in p.SEATS)
    return tuple(2*sum(owner == i for owner, _, _ in step.ballots) for i in p.SEATS)


def mandate_votes(step):
    positions = [set() for _ in p.SEATS]
    for i, _, side in step.ballots:
        positions[i].add(side)
    return tuple(next(iter(xs)) if len(xs) == 1 else 0 for xs in positions)


def support(step, w, method):
    if method == "B":
        for side in (-1, 1):
            if step.ballots and 3*sum(s == side for _, _, s in step.ballots) >= 2*len(step.ballots):
                return side
        return 0
    votes = mandate_votes(step)
    if 0 in votes:
        return 0
    if method == "U":
        return votes[0] if len(set(votes)) == 1 else 0
    if method in "QD" and 0 in step.roots:
        return 0
    if method == "D" and len(set(step.roots)) < 6:
        return 0
    for side in (-1, 1):
        bloc = [i for i in p.SEATS if votes[i] == side]
        if 3*sum(w[i] for i in bloc) < 2*sum(w):
            continue
        if method == "Q" and len({step.roots[i] for i in bloc}) < 3:
            continue
        return side
    return 0


def resolve(obj, step, policy):
    if obj.number not in step.reviews or policy == "V":
        return False
    if policy == "C":
        return True
    excluded = {0, step.chair, obj.author}
    if policy != "T":
        excluded.add(obj.subject)
    return step.independent_office and step.reviewer not in excluded


@lru_cache(None)
def run(k, name, rule):
    if rule not in RULES:
        raise ValueError("Unknown charter")
    key, method, policy, gate = rule
    records = []
    archive, pending = (), ()
    for step in p.traces(k)[name]:
        w = weights(k, step, key)
        side = support(step, w, method)
        archive += step.filings
        pending = tuple(obj for obj in pending + step.filings if not resolve(obj, step, policy))
        if policy == "L":
            archive = pending
        permitted = gate == "P" or (step.scoped and (gate == "A" or step.human))
        records.append(Record(w, side, archive, pending, bool(side and not pending and permitted)))
    return tuple(records)

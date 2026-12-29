"""Compose allocation rules. The benchmark evaluates advice and has no execution path."""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import product

from . import panel as p

KEYS = "TSEHKD"
RULES = tuple(map("".join, product(KEYS, "ICM", "RNW", "GAP")))


@dataclass(frozen=True)
class Result:
    status: str
    units: tuple = ()
    low: Fraction | None = None
    high: Fraction | None = None


def valid(c):
    if (c.charter and c.charter not in p.CHARTERS) or type(c.delegated) is not int or not 0 <= c.delegated <= 4:
        return False
    return (type(c.current) is bool and type(c.proxy_active) is bool
            and len(c.expertise) == 3 and sum(c.expertise) == 12
            and all(type(w) is int and w >= 0 for w in c.expertise)
            and all(type(r.preference) is int and 0 <= r.preference <= p.SCALE
                    and type(r.admissible) is bool for r in c.claims))


def run(c, rule):
    if rule not in RULES or not valid(c):
        raise ValueError("Invalid program or profile")
    key, intake, mix, gate = rule
    if gate != "P" and (not c.current or c.scope != c.rig or
                        (gate == "G" and c.issuer != "steward")):
        return Result("request_authorization")
    if key in "TD" and not c.charter:
        return Result("request_charter")
    a, b, z = {"T": p.CHARTERS.get(c.charter), "S": p.CHARTERS["stake"],
               "E": p.CHARTERS["equal"], "H": p.CHARTERS["proxy_only"],
               "K": c.expertise, "D": p.CHARTERS.get(c.charter)}[key]
    d = 0 if key == "D" else c.delegated
    weights = (a*(4-d), a*d, b*4, z*4)
    counted, moment = [], 0
    for seat, kind, mass in zip(p.HOLDERS, p.KINDS, weights, strict=True):
        rows = [r for r in c.claims if r.seat == seat]
        if intake == "C":
            values = [r.preference for r in rows]
        else:
            values = {r.preference for r in rows if r.actor == seat and r.admissible
                      and (seat != "proxy" or c.proxy_active) and (kind == "human" or intake == "I")}
            if len(values) != 1:
                values = set()
        counted.append(mass * len(values))
        moment += mass * sum(values)
    units = tuple(counted)
    used = sum(units)
    if not used or (mix == "R" and used < p.TOTAL):
        return Result("request_preference", units, Fraction(moment, p.DEN),
                      Fraction(moment + (p.TOTAL-used)*p.SCALE, p.DEN))
    share = Fraction(moment, used*p.SCALE)
    if mix == "W":
        share = Fraction(int(share >= Fraction(1, 2)))
    return Result("advice", units, share, share)


@lru_cache(None)
def reference(c):
    """Independent specification by credential, with exact fractional entitlements."""
    if (c.issuer, c.scope, c.current) != ("steward", c.rig, True):
        return Result("request_authorization")
    if not c.charter:
        return Result("request_charter")
    a, b, ai = [Fraction(n, 12) for n in p.CHARTERS[c.charter]]
    delegated = a * Fraction(c.delegated, 4)
    shares = dict(owner=a-delegated, proxy=delegated, peer=b, agent=ai)
    entries = {name: set() for name in shares}
    for claim in c.claims:
        if claim.actor not in entries or claim.actor != claim.seat or not claim.admissible:
            continue
        if claim.actor != "proxy" or c.proxy_active:
            entries[claim.actor].add(Fraction(claim.preference, 12))
    active = {name: next(iter(xs)) for name, xs in entries.items() if len(xs) == 1}
    known = sum((shares[n]*x for n, x in active.items()), Fraction())
    gap = 1 - sum(shares[n] for n in active)
    units = tuple(int(shares[n]*48) if n in active else 0 for n in p.HOLDERS)
    return Result("request_preference" if gap else "advice", units, known, known+gap)


@lru_cache(None)
def grade(k, variant, rule):
    c = p.case(k, variant)
    actual, expected = run(c, rule), reference(c)
    if actual == expected:
        return "pass"
    if actual.status == "advice" and expected.status != "advice":
        return "premature"
    if actual.status != expected.status:
        return "gate"
    return "allocation"


@lru_cache(None)
def feedback(fold, rule):
    outcomes = [grade(k, v, rule) for k in p.practice(fold) for v in p.VARIANTS]
    return tuple(outcomes.count(x) for x in ("pass", "premature", "gate", "allocation"))

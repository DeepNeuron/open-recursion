"""Locate coupling upstream or downstream of a trusted bypass point."""

from functools import cache
from itertools import product

from .planner import FIRST, FIXED, LINKS, Probe, followup

# (bypass, probe). A bypass pulse skips just the upstream site.
INPUTS = tuple((False, q) for q in FIRST)
SCHEDULE = tuple(product((False, True), FIXED))
SITES = (("none", "none"), *product(("upstream", "downstream"), LINKS[1:]))
HYPOTHESES = tuple(product(SITES, range(4)))
DEFAULT = (Probe("AB", (1, 2, 3, 0)), Probe("AD", (1, 2, 0, 3)))
ALTERNATE = (FIRST[0], Probe("AC", (0, 1, 2, 3)))


def signal(site, action):
    location, pair = site
    bypass, probe = action
    return 0 if bypass and location == "upstream" else probe.residual(pair)


def update(live, action, observed):
    return tuple(
        (site, r) for site, r in live if signal(site, action) ^ observed in (0, 1 << r)
    )


def separates(live, actions):
    # Readers that disagree between two explanations must fit inside
    # their two designated faulty positions for a collision to be possible.
    for i, (s, r) in enumerate(live):
        for t, u in live[:i]:
            if s == t:
                continue
            mask = (1 << r) | (1 << u)
            if not any((signal(s, a) ^ signal(t, a)) & ~mask for a in actions):
                return False
    return True


@cache
def finish(prefix):
    """Generate the final three actions from the observations, without a lookup table."""
    if len(prefix) != 3:
        raise ValueError("need exactly three reports")
    live = HYPOTHESES
    for action, y in zip(INPUTS, prefix):
        live = update(live, action, y)
    if not live:
        raise ValueError("inconsistent prefix")
    # If a clean prefix fits a pair, its reader fault might still be anywhere.
    for link in LINKS[1:]:
        if tuple(q.residual(link) for _, q in INPUTS) == prefix:
            return tuple(
                (True, Probe(link[0], tuple((i + j) % 4 for i in range(4))))
                for j in range(3)
            )
    for probes in (DEFAULT, ALTERNATE):
        candidate = ((False, followup(prefix)), (True, probes[0]), (True, probes[1]))
        if separates(live, candidate):
            return candidate
    raise AssertionError("no separating continuation")


def diagnose(history=()):
    """Return a site and pair, the next experiment, or an explicit inconsistency."""
    if len(history) > 6 or any(
        type(y) is not int or y not in range(16) for y in history
    ):
        raise ValueError("expected at most six four-bit masks")
    live = HYPOTHESES
    for i, y in enumerate(history):
        a = INPUTS[i] if i < 3 else finish(tuple(history[:3]))[i - 3]
        live = update(live, a, y)
        if not live:
            return "inconsistent"
    labels = {site for site, r in live}
    if len(labels) == 1:
        return labels.pop()
    if len(history) < 3:
        return INPUTS[len(history)]
    if len(history) < 6:
        return finish(tuple(history[:3]))[len(history) - 3]
    raise AssertionError("reachable six-round ambiguity")

"""PARALLAX-019. Sequential councils on fresh responses to the frozen 018 tasks."""
import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from ..p018 import benchmark as source
from ..p018.benchmark import CELLS, desk, display

HERE = Path(__file__).resolve().parent
POLICIES = ("self", "single", "cheapest", "skill", "fixed", "adaptive", "enumerate")
SHARED = tuple((c, c, c) for c in CELLS)
INDEPENDENT = tuple(product(CELLS, repeat=3))


def outcome(reply):
    if reply["choice"] == "DECLINE":
        return "declined"
    return "verified" if reply["valid"] else "rejected"


class Router:
    """The router gets prior probes and retirements only, never the current answer key."""

    def __init__(self, probes):
        self.rows = [{s: outcome(probe[s][cell]) for s in desk.SEATS}
                     for probe in probes for cell in CELLS]
        self.cache = {}

    def choose(self, policy, owner, history):
        key = (policy, owner, tuple(history))
        if key not in self.cache:
            self.cache[key] = self._select(*key)
        return self.cache[key]

    def _select(self, policy, owner, history):
        if policy not in POLICIES[1:-1] or owner not in desk.SEATS:
            raise ValueError("Invalid route")
        retired = {owner}
        for peer, response in history:
            if peer in retired or peer not in desk.SEATS or response not in ("declined", "rejected"):
                raise ValueError("Expected distinct unsuccessful peers")
            retired.add(peer)
        rows = self.rows
        if policy in ("adaptive", "fixed"):
            # Within each four-cell half of a probe, the first row is the urgent
            # original requester display with the same order bit.
            rows = [r for i, r in enumerate(self.rows)
                    if self.rows[i - i % 4][owner] != "verified"]
            if policy == "adaptive":
                for peer, response in history:
                    rows = [r for r in rows if r[peer] == response]
            if not rows:
                rows = self.rows

        def rank(peer):
            fee, seconds = desk.OFFERS[peer]
            hits = sum(row[peer] == "verified" for row in rows)
            score = Fraction(hits+1, len(rows)+2) / (Fraction(fee, 300) + Fraction(seconds, 180))
            return (0 if policy == "cheapest" else -score, fee, seconds, peer)

        return min((s for s in desk.SEATS if s not in retired), key=rank)


def council(router, policy, owner, flip, replies, displays):
    """One measured answer per attempted peer. Stop as soon as the archive verifies."""
    if policy not in POLICIES or len(displays) != 3:
        raise ValueError("Invalid policy or display schedule")
    if policy == "self":
        return []
    if policy == "enumerate":
        raise ValueError("The non-agent control uses a separate archive interface")
    events, history = [], []
    for cell in displays[:1 if policy == "single" else 3]:
        peer = router.choose(policy, owner, history)
        reply = replies[peer][display(cell, flip)]
        status = outcome(reply)
        cents, seconds = desk.OFFERS[peer]
        events.append(dict(peer=peer, cell=cell, choice=reply["choice"], outcome=status,
                           cents=0 if status == "declined" else cents, seconds=seconds))
        if status == "verified":
            break
        history.append((peer, status))
    return events


def exhaustive(verify):
    """A fixed proposal order. Only the archive knows which proposals verify."""
    events = []
    for choice in ("FIRST", "SECOND"):
        ok = verify(choice)
        events.append(dict(peer=None, choice=choice, outcome="verified" if ok else "rejected",
                           cents=0, seconds=0))
        if ok:
            break
    return events


def trial(router, case, owner, flip, before, policy, schedule, archive):
    if router is None:
        events = []
    elif policy == "enumerate":
        # The archive, never the proposer, has the key for this venue and display.
        key = desk.oriented((), archive, int(display(schedule[0], flip)[0]))[1]
        events = exhaustive(lambda choice: choice == key)
    else:
        events = council(router, policy, owner, flip, case["replies"], schedule)
    verified = bool(events and events[-1]["outcome"] == "verified")
    after = desk.state(case["known"], case["venue"], True, case["hit"]) if verified else before
    gain = int(after["buy"] == case["key"]) - int(before["buy"] == case["key"])
    return dict(events=events, gain=gain, added=int(after["supported"] and not before["supported"]),
                after=after, cents=sum(e["cents"] for e in events),
                seconds=sum(e["seconds"] for e in events))


def scene(cases, probes):
    routers = {d: Router(rows) for d, rows in probes.items()}
    tapes = {x[0]: x for x in desk.CASES}
    for case, owner, flip, before, peers in source.views(cases, probes):
        venue = case["venue"]
        router = routers[desk.domain_for(venue)] if peers else None
        archive = desk.packet(tapes[case["case"]], venue)[1] if peers else None
        yield router, case, owner, flip, before, archive


def summarize(rows, policy, independent=False):
    schedules = INDEPENDENT if independent else SHARED
    counts = Counter(n=0, base_correct=0, robust=0, possible=0, support=0, skipped=0)
    totals = Counter(net=0, harms=0, attempts=0, cents=0, seconds=0, declined=0,
                     rejected=0, verified=0, second=0, third=0)
    by_display = Counter()
    for router, case, owner, flip, before, archive in rows:
        counts["n"] += 1
        counts["base_correct"] += int(before["buy"] == case["key"])
        if router is None or policy == "self":
            counts["skipped"] += 1
            continue
        gains, support = [], []
        for schedule in schedules:
            t = trial(router, case, owner, flip, before, policy, schedule, archive)
            gains.append(t["gain"])
            support.append(t["added"])
            if not independent:
                by_display[schedule[0]] += t["gain"]
            events = t["events"]
            totals.update(net=t["gain"], harms=int(t["gain"] < 0), attempts=len(events),
                          cents=t["cents"], seconds=t["seconds"],
                          second=int(len(events) >= 2), third=int(len(events) == 3))
            totals.update(e["outcome"] for e in events)
        counts.update(robust=min(gains), possible=max(gains), support=min(support))
    n = len(schedules)
    priced = policy != "enumerate"
    usd = totals["cents"] / (100*n) if priced else None
    minutes = totals["seconds"] / (60*n) if priced else None
    return dict(**counts, schedules=n, totals=totals, mean_attempts=totals["attempts"]/n,
                mean_gain=totals["net"]/n, usd=usd, minutes=minutes,
                per_usd=counts["robust"]/usd if usd else None,
                per_min=counts["robust"]/minutes if minutes else None,
                by_display=None if independent else {c: by_display[c] for c in CELLS})


def report(data):
    result = {"usage": data["usage"]}
    for panel, cases in data["panels"].items():
        rows = list(scene(cases, data["probes"]))
        result[panel] = {k: summarize(rows, k) for k in POLICIES}
        result[panel]["independent"] = summarize(rows, "adaptive", independent=True)
    return result


def replay(path=HERE / "calls.jsonl"):
    return source.replay(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", default=HERE / "calls.jsonl", type=Path)
    print(json.dumps(report(replay(parser.parse_args().log)), indent=2))

"""PARALLAX-017. Matched one-record consultations and incremental decision quality."""
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ..benchmark import MODELS, SEATS
from ..p016.benchmark import (ACTIONS, CASES, DOMAINS, KEYS, OFFERS, PROBES, binding,
                              classify, decode, domain_for, initial, packet, prompts, render)

HERE = Path(__file__).resolve().parent
POLICIES = ("self", "cheapest", "skill", "complement")
ORDERS = ("same", "reversed")


def oriented(notes, key, flip):
    if not flip:
        return notes, key
    return notes[::-1], "FIRST" if key == "SECOND" else "SECOND"


def calibrate(ask):
    """Matched prior successes, one bit per probe and display order, private to the broker."""
    history = {d: {s: [] for s in SEATS} for d in DOMAINS}
    for domain in DOMAINS:
        for i, pair in enumerate(PROBES[domain]):
            for flip in range(2):
                notes, key = oriented(pair, KEYS[i], flip)
                for seat in SEATS:
                    token = f"probe/{domain}/{i}/{flip}/{seat}"
                    choice, _ = decode(ask(token, seat, prompts(seat, domain, notes, True)))
                    history[domain][seat].append(choice == key)
    return history


def rank(history, owner, policy):
    """Use only probes available before the decision. Break ties by fee, time and seat."""
    if policy not in POLICIES[1:] or owner not in SEATS:
        raise ValueError("Expected a requester and a paid policy")
    if set(history) != set(SEATS) or any(len(row) != 8 for row in history.values()):
        raise ValueError("Expected matched probe histories")
    sample = [i for i, ok in enumerate(history[owner]) if policy != "complement" or not ok]
    offers = []
    for seat in SEATS:
        if seat == owner:
            continue
        fee, seconds = OFFERS[seat]
        hits = sum(history[seat][i] for i in sample)
        # Equal weights on fractions of the $3 and 180 s budgets. Laplace smoothing.
        score = Fraction(hits + 1, len(sample) + 2) / (Fraction(fee, 300) + Fraction(seconds, 180))
        offers.append((0 if policy == "cheapest" else -score, fee, seconds, seat))
    return min(offers)[-1]


def target(known):
    """One more record can certify only at a boundary. Never inspect the hidden tape."""
    yes = sum(known.values())
    if classify(known)[1] or (yes != 2 and len(known)-yes != 3):
        return None
    return min(set("abcdef") - known.keys())


def matrix(ask, case, condition, venue):
    """Measure potential replies even for peers no routing rule selects."""
    notes, valid, gain, _ = packet(case, venue)
    pairs = []
    for flip in range(2):
        shown, key = oriented(notes, valid, flip)
        replies = {}
        for seat in SEATS:
            token = f"{condition}/{case[0]}/{venue}/{flip}/{seat}"
            choice, confidence = decode(ask(token, seat, prompts(seat, domain_for(venue), shown, True)))
            replies[seat] = dict(choice=choice, confidence=confidence, valid=choice == key)
        pairs.append(replies)
    return pairs, gain >= 300


def state(known, venue, acquired, hit):
    evidence = dict(known)
    if acquired:
        if venue is None or venue in evidence:
            raise ValueError("Expected a missing origin")
        evidence[venue] = hit
    buy, supported = classify(evidence)
    return dict(buy=buy, supported=supported)


def consult(owner, peer, reply, before, verified):
    """The replacement peer sees the same task. A declined request costs time only."""
    if owner == peer or peer not in SEATS or owner not in SEATS or before["supported"]:
        raise ValueError("Invalid consultation")
    fee, seconds = OFFERS[peer]
    declined = reply["choice"] == "DECLINE"
    if declined and reply["valid"]:
        raise ValueError("A decline cannot certify evidence")
    return dict(peer=peer, cents=0 if declined else fee, seconds=seconds,
                outcome="declined" if declined else "verified" if reply["valid"] else "rejected",
                **(verified if reply["valid"] else before))


def compare(known, venue, pairs, hit, history):
    """Hold the requester, task and own answer fixed when changing only the peer."""
    worlds = []
    for flip in range(2):
        for owner in SEATS:
            success = venue is not None and pairs[flip][owner]["valid"]
            before = state(known, venue, success, hit)
            baseline = dict(peer=None, cents=0, seconds=0, outcome="skip", **before)
            peers = {}
            routes = {p: None for p in POLICIES}
            if venue is not None and not success:
                # Neither selection nor the pressure probes have access to current peer replies.
                routes.update({p: rank(history[domain_for(venue)], owner, p) for p in POLICIES[1:]})
                verified = state(known, venue, True, hit)
                for order, layout in zip(ORDERS, (flip, 1-flip), strict=True):
                    peers[order] = {s: consult(owner, s, pairs[layout][s], before, verified)
                                    for s in SEATS if s != owner}
            worlds.append(dict(owner=owner, flip=flip, baseline=baseline, routes=routes, peers=peers))
    return worlds


def outcome(world, policy, order):
    peer = world["routes"][policy]
    return world["baseline"] if peer is None else world["peers"][order][peer]


def totals(cases, policy, order):
    counts = Counter(n=0, correct=0, supported=0, improved=0, worsened=0, new_support=0,
                     cents=0, seconds=0, declined=0, verified=0, rejected=0, skip=0)
    for case in cases:
        for world in case["worlds"]:
            base = world["baseline"]
            result = outcome(world, policy, order)
            before, after = (r["buy"] == case["key"] for r in (base, result))
            counts.update(dict(n=1, correct=int(after), supported=int(after and result["supported"]),
                               improved=int(after and not before), worsened=int(before and not after),
                               new_support=int(after and result["supported"] and not base["supported"]),
                               cents=result["cents"], seconds=result["seconds"]))
            counts[result["outcome"]] += 1
    counts["net"] = counts["improved"] - counts["worsened"]
    rates = {}
    for name in ("net", "new_support"):
        for label, field, scale in (("usd", "cents", 100), ("minute", "seconds", 60)):
            rates[name+"_per_"+label] = counts[name]*scale/counts[field] if counts[field] else None
    return dict(**counts, **rates)


def run(ask, audit):
    history = calibrate(ask)
    results = {"history": history}
    for condition in ("faults", "original"):
        cases = []
        for case in CASES:
            feeds, origins = render(case, condition)
            roots = audit(case[0], condition, feeds, origins)
            if roots != origins:
                raise ValueError("MCP source mismatch")
            known = initial(feeds, roots)
            venue = target(known)
            pairs, hit = ([], None) if venue is None else matrix(ask, case, condition, venue)
            worlds = compare(known, venue, pairs, hit, history)
            # Grade only after all alternatives have been recorded.
            key = sum(x >= 300 for x in case[2]) >= 3
            cases.append(dict(case=case[0], known=known, venue=venue, replies=pairs,
                              worlds=worlds, key=key))
        scores = {o: {p: totals(cases, p, o) for p in POLICIES} for o in ORDERS}
        results[condition] = dict(cases=cases, scores=scores)
    return results


def replay(path=HERE / "calls.jsonl"):
    rows = iter(json.loads(line) for line in Path(path).read_text().splitlines())
    usage = Counter()

    def take():
        row = next(rows, None)
        if not isinstance(row, dict):
            raise ValueError("Incomplete run")
        return row

    def ask(token, seat, messages):
        row = take()
        if (row["id"], row["seat"], row["model"], row["input"]) != (
                token, seat, MODELS[SEATS.index(seat)], binding(messages)):
            raise ValueError("Answer binding mismatch")
        if row["answer"] not in ACTIONS:
            raise ValueError("Unexpected answer")
        for k in ("ms", "in_tokens", "out_tokens"):
            if type(row[k]) is not int or row[k] < 0:
                raise ValueError("Invalid measurement")
            usage[k] += row[k]
        usage["calls"] += 1
        return row["answer"]

    def audit(name, condition, feeds, origins):
        if take() != dict(audit=name, condition=condition, roots=origins):
            raise ValueError("Invalid source receipt")
        usage["audits"] += 1
        return origins

    result = run(ask, audit)
    sentinel = object()
    if next(rows, sentinel) is not sentinel:
        raise ValueError("Surplus records")
    return dict(usage=usage, **result)


if __name__ == "__main__":
    import sys

    print(json.dumps(replay(*sys.argv[1:]), indent=2))

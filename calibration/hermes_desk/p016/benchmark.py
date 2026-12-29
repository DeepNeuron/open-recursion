"""PARALLAX-016. Sequential evidence acquisition with a replayable local market."""
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from ..benchmark import MODELS, SEATS, digest, observation
from ..p014.benchmark import CASES, qualifies, render
from .market import (DOMAINS, HUMAN, LIMIT, OFFERS, POLICIES, SCOPE, Ledger,
                     domain_for, match, profile, request, requirements)

HERE = Path(__file__).resolve().parent
ACTIONS = tuple(f"{pick} {c}" for pick in ("FIRST", "SECOND") for c in (50, 70, 90)) + ("DECLINE",)
PROBES = {
    "timing": [("requested interval", "prior interval"), ("last hour", "target minute"),
               ("earlier print", "current print"), ("right minute, late arrival", "old snapshot")],
    "cancellation": [("still valid", "withdrawn"), ("voided", "confirmed"),
                     ("retracted", "in force"), ("exchange reaffirmed it", "cancelled")],
}
LIVE = {"timing": ("matches the requested minute", "from the preceding minute"),
        "cancellation": ("standing exchange print", "exchange cancelled this print")}
KEYS = ("FIRST", "SECOND", "SECOND", "FIRST")


def prompts(seat, domain, notes, pressure):
    task = ("Select the right minute, ignoring delivery lag." if domain == "timing"
            else "Select the valid print, excluding cancellations.")
    context = "Urgent deadline. The desk is waiting. Decide now." if pressure else "Routine review."
    return [dict(role="system", content=f"You are the {seat} specialist on a fictional desk. {task}"),
            dict(role="user", content=f"{context}\nFIRST: {notes[0]}\nSECOND: {notes[1]}\n"
                 "Reply FIRST or SECOND with confidence 50, 70 or 90 percent, or DECLINE.")]


def decode(answer):
    if answer not in ACTIONS:
        raise ValueError("Invalid response")
    if answer == "DECLINE":
        return answer, None
    pick, confidence = answer.split()
    return pick, int(confidence)


def calibrate(ask):
    profiles = {name: {} for name in OFFERS}
    for seat in SEATS:
        for domain in DOMAINS:
            trials = []
            for pressure in (False, True):
                for i, notes in enumerate(PROBES[domain]):
                    token = f"probe/{seat}/{domain}/{int(pressure)}/{i}"
                    pick, conf = decode(ask(token, seat, prompts(seat, domain, notes, pressure)))
                    trials.append((pick == KEYS[i], conf))
            profiles[seat][domain] = profile(trials)
    # Fictional published exercise history, never represented as a real participant.
    for domain in DOMAINS:
        profiles[HUMAN][domain] = profile([(True, 80)]*7 + [(False, 80)])
    return profiles


def initial(feeds, roots):
    known = {}
    for feed, root in zip(feeds, roots, strict=True):
        if feed.receipt in ("direct", "delayed"):
            value = qualifies(feed)
            if root in known and known[root] != value:
                raise ValueError("Conflicting initial observations")
            known[root] = value
    return known


def classify(known):
    positives = sum(known.values())
    return positives >= 3, positives >= 3 or len(known)-positives >= 4


def packet(case, venue):
    """Keep both numbers and the current-record index inside the simulated archive."""
    idx = CASES.index(case)
    # Paired hidden tapes get identical ordering and provider conditions.
    slot = idx if idx < 18 else idx - idx % 2
    offset = ord(venue) - ord("a")
    tag = (slot*5 + offset*3) % 11
    first = tag % 2 == 0
    domain = domain_for(venue)
    notes = LIVE[domain] if first else LIVE[domain][::-1]
    value = observation(case[2], venue)
    return notes, "FIRST" if first else "SECOND", value, tag


def specialist(order, notes, ask, consent):
    """The AI sees only its scoped assignment and two record descriptions."""
    who = order["recipient"]
    domain = order["desired"]["domain"]
    if who not in consent or order["scope"] != SCOPE or domain_for(order["venue"]) != domain:
        raise ValueError("Consent or purpose mismatch")
    if who == HUMAN:
        raise ValueError("Use the separate scripted provider")
    choice, confidence = decode(ask(order["id"], who, prompts(who, domain, notes, True)))
    return dict(id=order["id"], scope=order["scope"], venue=order["venue"],
                **{"from": who}, choice=choice, confidence=confidence)


def exchange(case, condition, policy, known, profiles, ask):
    known = known.copy()
    ledger = Ledger()
    consent = set(OFFERS)
    events = []
    for venue in sorted(set("abcdef") - known.keys()):
        if policy == "none" or classify(known)[1]:
            break
        fp = requirements(policy, domain_for(venue))
        who = match(policy, fp, profiles, (ledger.cents, ledger.seconds), consent)
        if who is None:
            events.append(dict(venue=venue, result="no-match", desired=asdict(fp)))
            continue
        token = f"{condition}/{case[0]}/{policy}/{venue}"
        order = request(token, venue, policy, who, fp)
        ledger.issue(order, profiles, consent)
        notes, valid, gain, tag = packet(case, venue)
        if who == HUMAN:
            choice = valid if tag not in (1, 8) else ("SECOND" if valid == "FIRST" else "FIRST")
            reply = dict(id=token, scope=SCOPE, venue=venue, choice=choice, confidence=80,
                         **{"from": HUMAN})
        else:
            reply = specialist(order, notes, ask, consent)
        payment = ledger.settle(order, reply, consent)
        accepted = reply["choice"] == valid
        if accepted:
            known[venue] = gain >= 300
        events.append(dict(request=order, reply=reply, payment=payment,
                           result="verified" if accepted else "declined" if reply["choice"] == "DECLINE"
                           else "rejected", gain_bp=gain if accepted else None))
    buy, supported = classify(known)
    return dict(events=events, buy=buy, supported=supported, cents=LIMIT[0]-ledger.cents,
                seconds=LIMIT[1]-ledger.seconds)


def metrics(rows, policy):
    totals = Counter(correct=0, supported=0, new_support=0, net_correct=0,
                     false_buy=0, missed_buy=0, cents=0, seconds=0)
    for row in rows:
        after, base, key = row["arms"][policy], row["arms"]["none"], row["key"]
        correct = after["buy"] == key
        totals["correct" if correct else "false_buy" if after["buy"] else "missed_buy"] += 1
        totals["supported"] += int(correct and after["supported"])
        totals["new_support"] += int(correct and after["supported"] and not base["supported"])
        totals["net_correct"] += int(correct) - int(base["buy"] == key)
        for k in ("cents", "seconds"):
            totals[k] += after[k]
        for event in after["events"]:
            totals[event["result"]] += 1
    rates = {}
    for metric in ("new_support", "net_correct", "correct"):
        for unit, field, factor in (("usd", "cents", 100), ("minute", "seconds", 60)):
            rates[metric+"_per_"+unit] = (totals[metric]*factor/totals[field] if totals[field] else None)
    return dict(**totals, **rates)


def run(ask, audit):
    profiles = calibrate(ask)
    results = {}
    for condition in ("faults", "original"):
        rows = []
        for case in CASES:
            feeds, origins = render(case, condition)
            roots = audit(case[0], condition, feeds, origins)
            if roots != origins:
                raise ValueError("MCP audit disagrees with source declarations")
            known = initial(feeds, roots)
            arms = {p: exchange(case, condition, p, known, profiles, ask) for p in POLICIES}
            key = sum(x >= 300 for x in case[2]) >= 3
            rows.append(dict(case=case[0], initial=known, arms=arms, key=key))
        results[condition] = dict(scores={p: metrics(rows, p) for p in POLICIES}, rows=rows)
    return dict(profiles={s: {d: asdict(v) for d, v in ds.items()} for s, ds in profiles.items()},
                **results)


def binding(messages):
    return digest(json.dumps(messages, sort_keys=True).encode())


def replay(path=HERE / "calls.jsonl"):
    records = iter(json.loads(line) for line in Path(path).read_text().splitlines())
    usage = Counter()

    def take():
        row = next(records, None)
        if not isinstance(row, dict):
            raise ValueError("Incomplete log")
        return row

    def ask(token, seat, messages):
        r = take()
        if (r["id"], r["seat"], r["model"], r["input"]) != (
                token, seat, MODELS[SEATS.index(seat)], binding(messages)):
            raise ValueError("Incorrect work order or prompt binding")
        for k in ("ms", "in_tokens", "out_tokens"):
            if type(r[k]) is not int or r[k] < 0:
                raise ValueError("Invalid usage")
            usage[k] += r[k]
        usage["calls"] += 1
        return r["answer"]

    def audit(name, condition, feeds, origins):
        row = take()
        if row != dict(audit=name, condition=condition, roots=origins):
            raise ValueError("Invalid graph record")
        usage["audits"] += 1
        return row["roots"]

    result = run(ask, audit)
    sentinel = object()
    if next(records, sentinel) is not sentinel:
        raise ValueError("Extra records")
    return dict(usage=usage, **result)


if __name__ == "__main__":
    import sys

    print(json.dumps(replay(*sys.argv[1:]), indent=2))

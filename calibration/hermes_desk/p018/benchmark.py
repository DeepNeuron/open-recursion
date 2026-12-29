"""PARALLAX-018. Hold a request fixed and perturb the peer's view of one record."""
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from ..p017 import benchmark as desk

HERE = Path(__file__).resolve().parent
# Relative to the requester's display. Axis bits are order, wording, urgency removed.
CELLS = tuple("".join(bits) for bits in product("01", repeat=3))
POLICIES = ("self", "cheapest", "skill", "complement", "invariant")
PANELS = ("faults", "original")
# Valid and invalid descriptions, respectively. The original key sets their display.
PARAPHRASES = {
    "timing": [
        ("target time window", "preceding time window"),
        ("minute under review", "previous hour"),
        ("print from the target minute", "print from an earlier minute"),
        ("target minute delivered late", "outdated snapshot"),
        ("covers the minute under review", "covers the minute immediately before it"),
    ],
    "cancellation": [
        ("remains in effect", "was revoked"),
        ("validated", "invalidated"),
        ("remains active", "was rescinded"),
        ("the venue reconfirmed it", "voided"),
        ("the venue still honors this trade", "the venue voided this trade"),
    ],
}


def variant(seat, domain, idx, notes, key, cell):
    if cell not in CELLS:
        raise ValueError("Unknown intervention")
    if cell[1] == "1":
        pair = PARAPHRASES[domain][idx]
        notes = pair if key == "FIRST" else pair[::-1]
    shown, key = desk.oriented(notes, key, cell[0] == "1")
    return desk.prompts(seat, domain, shown, cell[2] == "0"), key


def trials(ask, tag, domain, idx, notes, key):
    answers = {}
    for seat in desk.SEATS:
        row = {}
        for cell in CELLS:
            messages, valid = variant(seat, domain, idx, notes, key, cell)
            choice, confidence = desk.decode(ask(f"{tag}/{seat}/{cell}", seat, messages))
            row[cell] = dict(choice=choice, confidence=confidence, valid=choice == valid)
        answers[seat] = row
    return answers


def calibration(ask):
    return {d: [trials(ask, f"probe/{d}/{i}", d, i, pair, desk.KEYS[i])
                for i, pair in enumerate(desk.PROBES[d])] for d in desk.DOMAINS}


def routes(probes, owner):
    """Use only past probes. A rescue must survive every transformation of a probe."""
    prior = {s: [p[s][c]["valid"] for p in probes for c in ("000", "100")] for s in desk.SEATS}
    peers = {k: desk.rank(prior, owner, k) for k in desk.POLICIES[1:]}
    candidates = []
    for seat in desk.SEATS:
        if seat == owner:
            continue
        rescues = sum(not p[owner][c]["valid"] and all(p[seat][x]["valid"] for x in CELLS)
                      for p in probes for c in ("000", "100"))
        if rescues:
            fee, seconds = desk.OFFERS[seat]
            score = rescues / (Fraction(fee, 300) + Fraction(seconds, 180))
            candidates.append((-score, fee, seconds, seat))
    return dict(self=None, **peers, invariant=min(candidates)[-1] if candidates else None)


def collect_matrix(ask, audit):
    probes = calibration(ask)
    panels = {}
    for panel in PANELS:
        cases = []
        for case in desk.CASES:
            feeds, origins = desk.render(case, panel)
            if audit(case[0], panel, feeds, origins) != origins:
                raise ValueError("Source mismatch")
            known = desk.initial(feeds, origins)
            venue = desk.target(known)
            replies, hit = {}, None
            if venue:
                notes, valid, gain, _ = desk.packet(case, venue)
                replies = trials(ask, f"{panel}/{case[0]}/{venue}", desk.domain_for(venue),
                                 4, notes, valid)
                hit = gain >= 300
            cases.append(dict(case=case[0], known=known, venue=venue, hit=hit, replies=replies,
                              key=sum(x >= 300 for x in case[2]) >= 3))
        panels[panel] = cases
    return dict(probes=probes, panels=panels)


def display(cell, flip):
    return str(int(cell[0]) ^ flip) + cell[1:]


def views(cases, probes):
    routing = {d: {s: routes(probes[d], s) for s in desk.SEATS} for d in desk.DOMAINS}
    for case in cases:
        venue, replies = case["venue"], case["replies"]
        for owner in desk.SEATS:
            for flip in (0, 1):
                success = bool(venue and replies[owner][display("000", flip)]["valid"])
                before = desk.state(case["known"], venue, success, case["hit"])
                peers = routing[desk.domain_for(venue)][owner] if venue and not success else {}
                yield case, owner, flip, before, peers


def score(cases, probes, policy, deadline=60):
    """One view counts once. Average charges over the eight alternative displays."""
    if policy not in POLICIES:
        raise ValueError("Unknown policy")
    counts = Counter(n=0, requested=0, late=0, robust=0, robust_support=0, possible=0,
                     base_correct=0, base_supported=0, stable_valid=0)
    cells = {c: Counter(correct=0, improved=0, worsened=0, support=0, verified=0,
                        rejected=0, declined=0, cents=0, seconds=0) for c in CELLS}
    for case, owner, flip, before, peers in views(cases, probes):
        peer = peers.get(policy)
        base_ok = before["buy"] == case["key"]
        counts.update(dict(n=1, requested=int(bool(peer)), base_correct=int(base_ok),
                           base_supported=int(before["supported"])))
        if not peer:
            continue
        verified = desk.state(case["known"], case["venue"], True, case["hit"])
        late = desk.OFFERS[peer][1] > deadline
        counts["late"] += int(late)
        gains, support, valid = [], [], []
        for cell, row in cells.items():
            reply = case["replies"][peer][display(cell, flip)]
            receipt = desk.consult(owner, peer, reply, before, verified)
            after = before if late else receipt
            gain = int(after["buy"] == case["key"]) - int(base_ok)
            gains.append(gain)
            support.append(int(after["supported"] and not before["supported"]))
            valid.append(reply["valid"])
            row.update(dict(improved=int(gain > 0), worsened=int(gain < 0), support=support[-1],
                            cents=receipt["cents"], seconds=receipt["seconds"]))
            row[receipt["outcome"]] += 1
        counts.update(dict(robust=min(gains), possible=max(gains), robust_support=min(support),
                           stable_valid=int(all(valid))))
    for row in cells.values():
        row["net"] = row["improved"] - row["worsened"]
        row["correct"] = counts["base_correct"] + row["net"]
        row["per_usd"] = 100*row["net"]/row["cents"] if row["cents"] else None
        row["per_min"] = 60*row["net"]/row["seconds"] if row["seconds"] else None
    usd = sum(x["cents"] for x in cells.values()) / (100*len(CELLS))
    minutes = sum(x["seconds"] for x in cells.values()) / (60*len(CELLS))
    return dict(**counts, cells=cells, usd=usd, minutes=minutes,
                per_usd=counts["robust"]/usd if usd else None,
                per_min=counts["robust"]/minutes if minutes else None)


def report(data, deadline=60):
    return {p: {k: score(cases, data["probes"], k, deadline) for k in POLICIES}
            for p, cases in data["panels"].items()}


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
                token, seat, desk.MODELS[desk.SEATS.index(seat)], desk.binding(messages)):
            raise ValueError("Answer binding mismatch")
        for key in ("ms", "in_tokens", "out_tokens"):
            if type(row[key]) is not int or row[key] < 0:
                raise ValueError("Invalid measurement")
            usage[key] += row[key]
        usage["calls"] += 1
        return row["answer"]

    def audit(name, panel, feeds, origins):
        if take() != dict(audit=name, condition=panel, roots=origins):
            raise ValueError("Invalid source receipt")
        usage["audits"] += 1
        return origins

    data = collect_matrix(ask, audit)
    sentinel = object()
    if next(rows, sentinel) is not sentinel or usage["calls"] != 1728 or usage["audits"] != 48:
        raise ValueError("Unexpected matrix size")
    return dict(usage=usage, **data)


if __name__ == "__main__":
    import sys

    data = replay(*sys.argv[1:])
    print(json.dumps(dict(usage=data["usage"], primary=report(data), tight=report(data, 40)), indent=2))

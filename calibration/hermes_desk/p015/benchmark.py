"""Delegate two receipt checks from prior probes. Replay requires no model server."""
import json
from collections import Counter
from pathlib import Path

from playground.parallax.live.independence import analyze

from ..benchmark import MODELS, SEATS, audit_roots, digest
from ..p014.benchmark import CASES, NOTES, PORTS, decisions, evidence, render

HERE = Path(__file__).resolve().parent
PROBES = json.loads((HERE / "probes.json").read_text())
RULES = {
    "time": "Check only the trade time. A previous interval is STALE. The requested minute is CURRENT even if delivery was late. Ignore cancellations.",
    "status": "Check only cancellation. A withdrawn or voided trade is VOID. Otherwise it is ACTIVE. Ignore timing.",
}
LABELS = {"time": ("CURRENT", "STALE"), "status": ("ACTIVE", "VOID")}
ARMS = ("majority", "trace", "metadata", "fixed", "delegated", "no_fallback")


def prompts(seat, task, note):
    a, b = LABELS[task]
    return [[dict(role="system", content=f"You are the {seat} reviewer on a fictional desk. " + RULES[task]),
             dict(role="user", content=f"Receipt: {note}\nClassify it. Reply {x} or {y}.")]
            for x, y in ((a, b), (b, a))]


def check(answer, i, task, note):
    labels = LABELS[task]
    choices = answer["choices"]
    binding = digest(json.dumps(prompts(SEATS[i], task, note), sort_keys=True).encode())
    if (answer["seat"] != SEATS[i] or answer["model"] != MODELS[i] or
            answer["task"] != task or answer["input"] != binding or
            not isinstance(choices, list) or len(choices) != 2 or any(x not in labels for x in choices)):
        raise ValueError("Invalid classification or prompt binding")
    if any(type(answer[k]) is not int or answer[k] < 0 for k in ("ms", "in_tokens", "out_tokens")):
        raise ValueError("Invalid usage")
    return choices[0] == labels[0] if choices[0] == choices[1] else None


def profile(pairs):
    """An unstable pair earns no credit. Neither negative may be accepted or unstable."""
    if len(pairs) != 4 or sum(key for _, key in pairs) != 2:
        raise ValueError("Need two positive and two negative controls")
    hits = sum(pred is True and key for pred, key in pairs)
    rejects = sum(pred is False and not key for pred, key in pairs)
    return dict(hits=hits, rejects=rejects, unstable=sum(p is None for p, _ in pairs),
                eligible=hits >= 1 and rejects == 2)


def qualify(probes, answers):
    scores = {task: {} for task in RULES}
    if len(answers) != len(RULES) * 6 * 4:
        raise ValueError("Missing calibration answers")
    it = iter(answers)
    for task in RULES:
        for i, seat in enumerate(SEATS):
            scores[task][seat] = profile([(check(next(it), i, task, note), key)
                                          for note, key in probes[task]])
    return scores


def delegate(scores, task, owner):
    """Maximize correct pairs among qualified reviewers. Break ties cyclically from owner."""
    eligible = [i for i, seat in enumerate(SEATS) if scores[task][seat]["eligible"]]
    return min(eligible, key=lambda i: (-scores[task][SEATS[i]]["hits"], (i-owner) % 6),
               default=None)


def assignments(scores):
    for i in range(6):
        for task in RULES:
            chosen = delegate(scores, task, i)
            yield i, task, chosen


def metadata(feed, task):
    return feed.receipt != {"time": "cached", "status": "withdrawn"}[task]


def review(feeds, scores, answers):
    """Seal routing before using any evaluation responses. Always collect fixed controls."""
    fixed, routed, strict = [True]*6, [True]*6, [True]*6
    expected = sum(1 + (chosen is not None and chosen != i) for i, _, chosen in assignments(scores))
    if len(answers) != expected:
        raise ValueError('Unexpected number of classifications')
    it = iter(answers)
    trail = []
    for i, task, chosen in assignments(scores):
        note = NOTES[feeds[i].receipt]
        local = check(next(it), i, task, note)
        if chosen is None:
            result = None
        elif chosen == i:
            result = local
        else:
            result = check(next(it), chosen, task, note)
        fallback = result is None
        accepted = metadata(feeds[i], task) if fallback else result
        fixed[i] &= local is True
        routed[i] &= accepted
        strict[i] &= result is True
        trail.append(dict(owner=SEATS[i], task=task, reviewer=None if chosen is None else SEATS[chosen],
                          fixed=local, model=result, fallback=fallback, accepted=accepted))
    return dict(fixed=fixed, delegated=routed, no_fallback=strict), trail


def verdict(keep):
    return "use" if keep else "exclude"


def report(i, feed, keep, graph, parents, trail):
    record = evidence(i, feed, verdict(keep), graph, parents)
    # The owner reports a decision. Only reviewers whose answers counted contributed models.
    checks = trail[2*i:2*i+2]
    record["lineage"]["models"] = sorted({MODELS[SEATS.index(c["reviewer"])]
                                           for c in checks if not c["fallback"]})
    return record


def predict(feeds, masks, roots):
    votes = {arm: decisions(feeds, [verdict(x) for x in mask], roots)
             for arm, mask in masks.items()}
    return {arm: votes[arm]["parallax"] if arm in votes else votes["fixed"][arm] for arm in ARMS}


def summarize(rows):
    scores, pairs = {}, {}
    for arm in ARMS:
        scores[arm] = dict(correct=sum(r[arm] == r["key"] for r in rows),
                           false_buy=sum(r[arm] and not r["key"] for r in rows),
                           missed_buy=sum(not r[arm] and r["key"] for r in rows))
        diff = [r for r in rows if r[arm] != r["delegated"]]
        wins = sum(r["delegated"] == r["key"] for r in diff)
        if arm != "delegated":
            pairs[arm] = [wins, len(diff)-wins, len(rows)-len(diff)]
    return dict(scores=scores, wins_losses_ties=pairs)


def schedule():
    for block, probes in enumerate(PROBES):
        yield block, "probe", probes
        for case in CASES[8*block:8*block+8]:
            for condition in ("original", "faults"):
                yield block, condition, case


def replay(path=HERE / "run.jsonl"):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    profiles, usage, panels, routes = [], Counter(), {}, {}
    for (block, kind, item), row in zip(schedule(), rows, strict=True):
        answers = row["answers"]
        if (row["block"], row["kind"]) != (block, kind):
            raise ValueError("Out of order")
        for a in answers:
            usage["calls"] += 2
            for k in ("ms", "in_tokens", "out_tokens"):
                usage[k] += a[k]
        if kind == "probe":
            scores = qualify(item, answers)
            profiles.append(scores)
            if row["profiles"] != scores:
                raise ValueError("Profile mismatch")
            continue
        feeds, origins = render(item, kind)
        masks, trail = review(feeds, scores, answers)
        if item[0] != row["case"] or row["routes"] != trail:
            raise ValueError("Case or route mismatch")
        for route in trail:
            reviewer = route["reviewer"]
            state = ("unqualified" if reviewer is None else "unstable" if route["fallback"] else
                     "local" if reviewer == route["owner"] else "reassigned")
            counts = routes.setdefault(route["task"], Counter())
            counts[state] += 1
            feed = feeds[SEATS.index(route["owner"])]
            counts["agrees_with_metadata"] += route["accepted"] == metadata(feed, route["task"])
        for visibility, graph in (("disclosed", origins), ("masked", PORTS)):
            history = [dict(id=1, type="challenge", role="Audit")]
            for i, feed in enumerate(feeds):
                record = report(i, feed, masks["delegated"][i], graph, list(range(2, 2+i)), trail)
                history.append(dict(id=i+2, target=1, author=SEATS[i], **record))
            roots = audit_roots(analyze(history)[0])
            if roots != graph or row[visibility] != roots:
                raise ValueError("Incorrect MCP lineage")
            pred = predict(feeds, masks, roots)
            key = sum(x >= 300 for x in item[2]) >= 3
            panels.setdefault(kind+"_"+visibility, []).append(dict(case=item[0], key=key, **pred))
    return dict(profiles=profiles, routes=routes, usage=usage,
                panels={k: summarize(v) for k, v in panels.items()}, cases=panels)


if __name__ == "__main__":
    import sys

    print(json.dumps(replay(*sys.argv[1:]), indent=2))

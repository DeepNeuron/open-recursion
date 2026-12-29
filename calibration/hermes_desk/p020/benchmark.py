"""Grade an immutable operational state and its agent's direct forecasts separately."""
import argparse
import json
from collections import Counter

from . import laws as lab
from .protocol import ARMS, HERE, MODELS, SEATS, expression, job, replay


def truth(world):
    return tuple(lab.hidden(world, *point) for point in lab.GRID)


def reference(world, panel):
    """Use only the compatibility set, then undo the channel permutation for scoring."""
    fitting = lab.matches(world, panel)
    if len(fitting) != 1:
        return None
    (vector,) = fitting
    return tuple(vector[lab.GRID.index(lab.visible(p, panel))] for p in lab.GRID)


def audit():
    """Check instrument identifiability and the split before reading agent scores."""
    if set(lab.TRAIN) & set(lab.TEST) or sorted(lab.TRAIN+lab.TEST) != list(range(27)):
        raise ValueError("Invalid holdout split")
    if not set(lab.DIRECT) <= set(lab.TEST):
        raise ValueError("Forecast leakage")
    for panel in lab.PANELS:
        for world in lab.WORLDS:
            if world in lab.DETERMINATE:
                if reference(world, panel) != truth(world):
                    raise ValueError("Reference cannot recover the state")
                shown = {r[1:4] for r in lab.observations(world, panel)}
                reserved = {lab.visible(lab.GRID[i], panel) for i in lab.TEST}
                if shown & reserved:
                    raise ValueError("Leaked preparation")
            elif reference(world, panel) is not None:
                raise ValueError("Reference failed to abstain")
            for arm in ARMS:
                for seat in SEATS:
                    _, messages, _ = job("law", arm, world, panel, seat)
                    body = messages[1]["content"]
                    rows = [tuple(map(int, line.split())) for line in body.splitlines()[2:-1]]
                    expected = [r[:5] if arm == "raw" else r for r in lab.observations(world, panel)]
                    if rows != expected or world in body.split():
                        raise ValueError("Proposal isolation failed")


def predict(vector, ids):
    return tuple(lab.drive(i)+vector[i] for i in ids) if vector is not None else None


def effects(ys):
    return tuple(y-x for x, y in zip(ys[::2], ys[1::2], strict=True))


def compare(actual, expected):
    return sum(x == y for x, y in zip(actual, expected, strict=True)) if actual is not None else 0


def evaluate(world, panel, proposal, forecast):
    expr = expression(proposal)
    vec = lab.signature(expr, panel) if expr is not None else None
    action = proposal.split()[0]
    row = dict(proposal=proposal, action=action, direct=forecast)
    if world not in lab.DETERMINATE:
        return dict(**row, abstained=action == "UNKNOWN")
    target = truth(world)
    inputs = lab.variables(vec) if vec is not None else None
    actual = predict(target, lab.DIRECT)
    direct_hits = compare(forecast, actual)
    predicted = predict(vec, lab.DIRECT)
    recovered = vec == target and action == ("KEEP" if world == "null" else "STATE")
    return dict(**row, inputs=inputs, exact_inputs=inputs == lab.variables(target),
                train=compare(predict(vec, lab.TRAIN), predict(target, lab.TRAIN)),
                test=compare(predict(vec, lab.TEST), predict(target, lab.TEST)),
                executed=predicted, equivalent=vec == target, recovered=recovered,
                direct_hits=direct_hits, effect_hits=compare(effects(forecast), effects(actual)),
                consistent=forecast == predicted, joint=recovered and direct_hits == len(lab.DIRECT))


def tally(rows):
    """Pair only presentations of the very same role, law and arm."""
    counts = Counter(proposals=0, pairs=0, paired_joint=0, paired_rule=0,
                     paired_inputs=0, train=0, test=0, recovered=0, exact_inputs=0,
                     direct_hits=0, effect_hits=0, consistent=0, all_direct=0,
                     KEEP=0, UNKNOWN=0, STATE=0)
    for pair in rows:
        counts["pairs"] += 1
        for flag, metric in (("joint", "paired_joint"), ("recovered", "paired_rule"),
                             ("exact_inputs", "paired_inputs")):
            counts[metric] += int(all(r[flag] for r in pair))
        for row in pair:
            counts["proposals"] += 1
            counts[row["action"]] += 1
            for name in ("train", "test", "recovered", "exact_inputs",
                         "direct_hits", "effect_hits", "consistent"):
                counts[name] += int(row[name])
            counts["all_direct"] += int(row["direct_hits"] == len(lab.DIRECT))
    return counts


def report(proposals, forecasts):
    output = {}
    for arm in ARMS:
        rows = {}
        for world in lab.WORLDS:
            rows[world] = {}
            for seat in SEATS:
                pair = []
                for panel in lab.PANELS:
                    key = arm, world, panel, seat
                    pair.append(evaluate(world, panel, proposals[key], forecasts.get(key)))
                rows[world][seat] = pair
        metrics = tally(rows[w][s] for w in lab.DISCOVERY for s in SEATS)
        by_seat = {s: tally(rows[w][s] for w in lab.DISCOVERY) for s in SEATS}
        controls = {}
        for w in ("null", "alias", "omitted"):
            replies = [r for pair in rows[w].values() for r in pair]
            controls[w] = {k: sum(r["action"] == k for r in replies)
                           for k in ("STATE", "KEEP", "UNKNOWN")}
            if w == "null":
                controls[w]["zero_equivalent"] = sum(r["equivalent"] for r in replies)
                controls[w]["direct_hits"] = sum(r["direct_hits"] for r in replies)
        output[arm] = dict(discovery=metrics, by_seat=by_seat, controls=controls, rows=rows)

    # Give both non-agent baselines the identical paired discovery denominator.
    baselines = {}
    for name in ("keep", "search"):
        total = Counter(pairs=0, paired_rule=0, test=0, six=0, effects=0)
        for w in lab.DISCOVERY:
            for _ in SEATS:
                correct = []
                for p in lab.PANELS:
                    vec = (0,)*len(lab.GRID) if name == "keep" else reference(w, p)
                    target = truth(w)
                    correct.append(vec == target)
                    total["test"] += compare(predict(vec, lab.TEST), predict(target, lab.TEST))
                    actual, expected = predict(vec, lab.DIRECT), predict(target, lab.DIRECT)
                    total["six"] += compare(actual, expected)
                    total["effects"] += compare(effects(actual), effects(expected))
                total["paired_rule"] += int(all(correct))
                total["pairs"] += 1
        baselines[name] = total
    return dict(arms=output, baselines=baselines, models=dict(zip(SEATS, MODELS, strict=True)),
                compatible={w: [len(lab.matches(w, p)) for p in lab.PANELS] for w in lab.WORLDS})


def score(path=HERE / "calls.jsonl"):
    audit()
    (proposals, forecasts), usage = replay(path)
    return dict(usage=usage, **report(proposals, forecasts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", default=HERE / "calls.jsonl", type=Path)
    print(json.dumps(score(parser.parse_args().log), indent=2))

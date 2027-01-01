"""Reference replay using six-tick schedules and complete evidence classes."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from . import reader

FROZEN = "2d25417c91888a0ae71a7e776bb12bc246436cfbae7199536e0921cc4b617558"
SITES = "IX"
SYNC = [(x, t, t) for x in SITES for t in range(4)]
LATE = [(x, a, t) for x in SITES for t in range(4) for a in range(t)]
WORDS = tuple(map("".join, product(SITES, repeat=4)))


def laws():
    # Six is a common multiple. Enumerate whole cyclic schedules of
    # site-to-site functions, including schedules outside the hypothesis.
    for rule in product(("II", "IX", "XI", "XX"), repeat=6):
        period = next(k for k in range(1, 7) if rule[k:] + rule[:k] == rule)
        if period <= 3:
            for source in (("static",) if period == 1 else ("age", "external")):
                yield source, period, rule


def histories(law):
    source, period, rule = law
    index = 2 if source == "external" else 1
    archive = {key: rule[key[index]][SITES.index(key[0])] for key in SYNC + LATE}
    # External ticks 11 through 14 correspond to schedule positions 5,0,1,2.
    schedule = (rule[-1:] + rule[:3]) if index == 2 else rule[:4]
    targets = []
    for start in SITES:
        path = start
        for transition in schedule:
            path += transition[SITES.index(path[-1])]
        targets.append((source, period, path[1:]))
    return archive, targets


def contradicts(start, word):
    path = start + word
    return any(path[i] == path[j] and path[i+1] != path[j+1]
               for j in range(4) for i in range(j))


def score(record, start, truth, multiplicity):
    got = reader.infer(record, start)
    if not truth or got != truth:
        raise AssertionError((record, start, truth, got))
    labels, periods, paths = map(set, zip(*truth))
    counts = Counter()
    n = multiplicity * len(WORDS)
    counts.update(cases=n, time_required=n * ("static" not in labels),
                  clock_known=n * (len(labels) == 1), age_known=n * (labels == {"age"}),
                  period_known=n * (len(periods) == 1), path_known=n * (len(paths) == 1),
                  clock_only=n * (len(labels) == 1 < len(paths)))
    for word in WORDS:
        verdict = reader.effects(got, word)
        if (False in verdict) != (word in paths) or (True in verdict) != bool(paths - {word}):
            raise AssertionError((record, start, word, verdict))
        if len(verdict) > 1:
            counts["ambiguous"] += multiplicity
        elif True in verdict:
            counts["effect"] += multiplicity
            counts["age_effect"] += multiplicity * (labels == {"age"})
        else:
            counts["no_effect"] += multiplicity
            counts["age_explains_contradiction"] += multiplicity * (
                labels == {"age"} and contradicts(start, word)
            )
    return counts


def replay():
    if sha256(Path(reader.__file__).read_bytes()).hexdigest() != FROZEN:
        raise ValueError("Reader changed since freeze")
    worlds = [histories(law) for law in laws()]
    totals, complete = {}, {}
    choices = 0
    for condition in ("aligned", "selected", "all_delays"):
        groups = defaultdict(list)
        for mask in range(256):
            for archive, targets in worlds:
                sync = {k: archive[k] for i, k in enumerate(SYNC) if mask & (1 << i)}
                contrast = min(((x, a, b) for x, a, b in LATE
                                if (x, a, a) in sync and (x, b, b) in sync
                                and archive[x, a, a] != archive[x, b, b]), default=None)
                if condition == "selected":
                    if reader.select(sync) != contrast:
                        raise AssertionError(sync)
                    choices += int(contrast is not None)
                if condition == "all_delays":
                    sync.update((k, archive[k]) for k in LATE)
                elif condition == "selected" and contrast:
                    sync[contrast] = archive[contrast]
                groups[tuple(sync.items())].append(targets)
        totals[condition], complete[condition] = Counter(), Counter()
        for key, rows in groups.items():
            aligned = {k: v for k, v in key if k[1] == k[2]}
            if reader.select(aligned):
                sources = {pair[0][0] for pair in rows}
                if condition == "aligned" and sources != {"age", "external"}:
                    raise AssertionError(key)
                if condition != "aligned" and len(sources) != 1:
                    raise AssertionError(key)
            for i, start in enumerate(SITES):
                row = score(dict(key), start, {pair[i] for pair in rows}, len(rows))
                totals[condition].update(row)
                if len(aligned) == 8:
                    complete[condition].update(row)
        if totals[condition]["cases"] != 148 * 256 * 2 * 16:
            raise AssertionError(totals)
    return dict(laws=len(worlds), archive_cases=len(worlds)*256, contrasts=choices,
                totals=totals, complete_aligned_subset=complete)


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))

"""Post-run audit. Count exact routed requests once, and trace any shared error."""
from collections import defaultdict
import csv

from . import protocol as p, score


def report(path):
    data, _ = score.load(path)
    requests = defaultdict(dict)
    bad = defaultdict(list)
    with path.open() as f:
        for c,row in zip(data, csv.DictReader(f), strict=True):
            if c.stage not in ("route","reverse"):
                continue
            key = row["request_sha256"]
            labels = (p.gold(c),data[c])
            if requests[c.stage].setdefault(key, labels) != labels:
                raise ValueError("cannot collapse conflicting repeats")
            if labels[0] != labels[1] and c.target:
                bad[key].append(c)
    for arm, values in sorted(requests.items()):
        print(arm, sum(g==y for g,y in values.values()), "/", len(values), "unique requests")
    bodies = {x:x for x in p.library()}
    for key,cases in sorted(bad.items()):
        c = cases[0]
        picked = p.bundle(data,c.seat)
        msg = p.payload(c,data,bodies,picked)["messages"][1]["content"]
        print(p.SEATS[c.seat], c.stage, len(cases), "blocks", key)
        print(msg, "Observed", p.WORDS[data[c]], "expected", p.WORDS[p.gold(c)])


if __name__ == "__main__":
    report(p.HERE/"responses.csv")

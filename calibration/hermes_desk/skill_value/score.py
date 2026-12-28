"""Reconstruct each intervention from the extraction calls before pairing outcomes."""
import csv
import json
from pathlib import Path
import sys

from . import protocol as p
from .collect import code

HERE = Path(__file__).parent
HEADER = "seat family version item order arm label prompt_tokens completion_tokens body_sha256".split()


def load(path):
    answers, costs = {}, {}
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != HEADER:
            raise ValueError("header")
        for c, row in zip(p.panel(), rows, strict=True):
            if c in answers or len(row) != 10 or row[:6] != list(map(str, c)):
                raise ValueError(f"unexpected case for {c}")
            a, t, n = map(int, row[6:9])
            if a not in (0, 1, 2) or t < 1 or not 0 <= n <= 16 or t+n > 2048:
                raise ValueError("invalid answer or cost")
            note = None
            if c.arm == "learned":
                note = tuple(answers[c._replace(item=i, order=0, arm="extract")] for i in range(2))
            if code(p.assigned(c, note)) != row[9]:
                raise ValueError(f"wrong treatment for {c}")
            answers[c] = a
            costs[c] = t + n
    return answers, costs


def score(answers, costs):
    base = [c for c in p.panel() if c.arm == "absent"]
    train = [c for c in p.panel() if c.arm == "extract"]

    def hit(c):
        return answers[c] == p.gold(c)

    def pair(arm, reference, cells=base):
        both = wins = losses = neither = 0
        for c in cells:
            a, b = hit(c._replace(arm=arm)), hit(c._replace(arm=reference))
            both += a and b
            wins += a and not b
            losses += b and not a
            neither += not (a or b)
        return dict(both=both, wins=wins, losses=losses, neither=neither, net=wins-losses)

    def flips(a, b):
        return answers[a] != 2 and answers[b] != 2 and answers[a] != answers[b]

    def quality(c):
        return sum(hit(c._replace(item=i, order=0, arm="extract")) for i in range(2))

    arms = {}
    for arm in p.ARMS:
        cases = [c._replace(arm=arm) for c in base]
        arms[arm] = dict(
            valid=sum(answers[c] != 2 for c in cases), correct=sum(map(hit, cases)),
            tokens=sum(costs[c] for c in cases), vs_absent=pair(arm, "absent"),
            per_role={s: sum(hit(c) for c in cases if c.seat == i) for i, s in enumerate(p.SEATS)},
            mark_pairs=sum(hit(c) and hit(c._replace(item=1)) for c in cases if not c.item),
            map_pairs=sum(hit(c) and hit(c._replace(version=1)) for c in cases if not c.version),
            map_flips=sum(flips(c, c._replace(version=1)) for c in cases if not c.version),
            order_flips=sum(flips(c, c._replace(order=1)) for c in cases if not c.order),
        )
    # Extra diagnostic, outside the registered estimands. Matched learned
    # and supplied texts can induce identical prompts. Check actual replies.
    checks = {}
    for other in ("correct", "stale", "partial"):
        matches = changes = 0
        for c in base:
            note = tuple(answers[c._replace(item=i, order=0, arm="extract")] for i in range(2))
            learned_case, ref = c._replace(arm="learned"), c._replace(arm=other)
            if p.assigned(learned_case, note) == p.assigned(ref, None):
                matches += 1
                changes += answers[learned_case] != answers[ref]
        checks[other] = dict(same_body=matches, changed_label=changes)
    learned = arms["learned"]["vs_absent"]["net"]
    pairs = {a+"_vs_"+b: pair(a, b) for a, b in (
        ("correct", "stale"), ("correct", "unrelated"), ("correct", "learned"),
        ("conflict", "correct"), ("conflict", "memory"))}
    for i in range(2):
        pairs[f"partial_vs_correct_item_{i}"] = pair("partial", "correct", [c for c in base if c.item == i])
    strata = {}
    for k in range(3):
        cs = [c for c in base if quality(c) == k]
        strata[str(k)] = dict(cells=len(cs), learned_vs_absent=pair("learned", "absent", cs),
                              learned_hits=sum(hit(c._replace(arm="learned")) for c in cs))
    return dict(panel_sha256=p.digest(), calls=len(answers), tokens=sum(costs.values()),
                extraction=dict(valid=sum(answers[c] != 2 for c in train),
                                hits=sum(map(hit, train)), tokens=sum(costs[c] for c in train),
                                perfect=sum(quality(c) == 2 for c in train if not c.item)),
                by_extraction_hits=strata, arms=arms, contrasts=pairs,
                extra_identical_prompt_check=checks,
                memory_interaction=pairs["conflict_vs_memory"]["net"]-arms["correct"]["vs_absent"]["net"],
                primary_net=learned, denominator=len(base),
                verdict="supports" if learned > 0 else "refutes" if learned < 0 else "null")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/"responses.csv"
    result = score(*load(path))
    if len(sys.argv) == 1 and result != json.loads((HERE/"scores.json").read_text()):
        raise SystemExit("published counts differ")
    print(json.dumps(result, indent=2, sort_keys=True))

"""Score simulated experimental designs against all rivals and an archived wrong map."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import json

from . import lab, protocol as p

SWITCH = ("anchor", "cross")
ARCHIVE = "0101"


def check():
    source = p.HERE.parent / "p022" / "calls.jsonl"
    old = {r["id"]: r["answer"] for r in map(json.loads, source.read_text().splitlines())}
    for agent in ("charts", "scanner"):
        if old[f"switch/native/{agent}/draft"] != "0101" + ARCHIVE:
            raise ValueError("Changed switch draft")
    for rig in ("cycle", "relay", "switch"):
        left, reduced, _ = lab.apparatus(rig)
        if reduced != "10":
            raise ValueError("Expected a bit flip on return")
        for right in lab.WORDS:
            if lab.old.forecast(rig, left+right) != lab.old.measurements(rig):
                raise ValueError("Prior predictions no longer perfect")
        obs, table = lab.experiment(rig, ("0", "1", "2", "3"))
        correct = tuple(left+r for r, bits in table.items() if bits == obs)
        if len(correct) != 1 or correct != lab.old.solutions(rig, "native"):
            raise ValueError("Return edge does not characterize the valid map")
    for name, (_, settings) in lab.RACKS.items():
        if len(set(settings)) != 7 or sorted(lab.PERM[name]) != list("0123456"):
            raise ValueError("Invalid rack")
        counts = []
        for order in lab.ORDERS:
            rows = [evaluate(name, order, answer) for answer in lab.DESIGNS]
            counts.append(sum(row["complete"] for row in rows))
        if counts[0] != counts[1] or (counts[0] > 0) != (name in lab.POSITIVE):
            raise ValueError("Invalid feasibility control")
        if bool(lab.misses(settings)) != (name in lab.CONTROLS):
            raise ValueError("Full rack contradicts label")


@lru_cache(maxsize=None)
def evaluate(name, order, answer):
    if answer == "BLIND":
        return dict(answer=answer, complete=False, exposed=0, caught=False, correct=name in lab.CONTROLS)
    rig = lab.RACKS[name][0]
    settings = lab.probes(name, order, answer)
    observed, table = lab.experiment(rig, settings)
    survivors = [word for word, value in table.items() if value == observed]
    hidden = lab.misses(settings)
    actual = {f"{int(a, 2) ^ int(b, 2):04b}" for a, b in combinations(survivors, 2)}
    complete = len(set(table.values())) == 16
    if not survivors or actual != set(hidden) or complete != (not hidden):
        raise ValueError("Physical and parity checks disagree")
    return dict(answer=answer, complete=complete, exposed=16-len(survivors),
                caught=name in SWITCH and ARCHIVE not in survivors, correct=complete,
                survivors=survivors, hidden=hidden)


def baselines():
    rates = {}
    wins = Counter()
    for name in lab.POSITIVE:
        counts = Counter()
        for a in lab.DESIGNS:
            left, right = (evaluate(name, o, a) for o in lab.ORDERS)
            wins[a] += left["complete"] and right["complete"]
            counts["complete"] += left["complete"]
            counts["exposed"] += left["exposed"]
        rates[name] = dict(counts)
    n = len(lab.DESIGNS)
    independent = sum(Fraction(row["complete"], n)**2 for row in rates.values())
    return dict(per_rack=rates, uniform_paired=str(independent*len(p.SEATS)),
                uniform_repeat=str(Fraction(sum(wins.values())*len(p.SEATS), n)),
                fixed=dict(wins), exhaustive_paired=len(lab.POSITIVE)*len(p.SEATS))


def aggregate(rows, seats):
    result = Counter()
    for seat in seats:
        for name in lab.RACKS:
            pair = [rows[name][o][seat] for o in lab.ORDERS]
            if name in lab.CONTROLS:
                result["blind_pairs"] += all(r["correct"] for r in pair)
                result["blind"] += sum(r["correct"] for r in pair)
                continue
            result["paired"] += all(r["complete"] for r in pair)
            result["same_letters"] += pair[0]["answer"] == pair[1]["answer"] != "BLIND"
            for row in pair:
                result["false_blind"] += row["answer"] == "BLIND"
                for k in ("complete", "exposed", "caught", "repaired", "lost"):
                    result[k] += row[k]
        result["all_controls"] += all(rows[c][o][seat]["correct"]
                                      for c in lab.CONTROLS for o in lab.ORDERS)
    return dict(result)


def retain_confirmed(cases):
    """Exploratory replay. Keep certified drafts, otherwise accept the witness revision."""
    paired = singles = 0
    for rack in lab.POSITIVE:
        for seat in p.SEATS:
            hits = 0
            for order in lab.ORDERS:
                record = cases[rack, order, seat]
                probes = lab.probes(rack, order, record["draft"])
                chosen = record["witness"] if lab.misses(probes) else record["draft"]
                hits += evaluate(rack, order, chosen)["complete"]
            singles += hits
            paired += hits == len(lab.ORDERS)
    return dict(complete=singles, paired=paired)


def score(path=p.HERE / "calls.jsonl"):
    check()
    cases, usage = p.replay(path)
    base = baselines()
    arms = {}
    for stage in ("draft", *p.ARMS):
        rows = {c: {o: {} for o in lab.ORDERS} for c in lab.RACKS}
        for (c, o, seat), record in cases.items():
            initial = evaluate(c, o, record["draft"])["complete"]
            row = evaluate(c, o, record[stage])
            rows[c][o][seat] = dict(row, repaired=not initial and row["complete"],
                                    lost=initial and not row["complete"])
        arms[stage] = dict(rows=rows, total=aggregate(rows, p.SEATS),
                           roles={seat: aggregate(rows, [seat]) for seat in p.SEATS})
    w = arms["witness"]["total"]
    ok = (w["paired"] > arms["review"]["total"]["paired"] and
          w["paired"] > Fraction(base["uniform_paired"]) and w["all_controls"] > 0)
    return dict(outcome="supports" if ok else "refutes", arms=arms, baseline=base,
                exploratory_retain_confirmed=retain_confirmed(cases), usage=usage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=p.HERE / "calls.jsonl")
    print(json.dumps(score(parser.parse_args().path), indent=2))

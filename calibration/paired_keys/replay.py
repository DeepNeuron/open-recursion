"""Validate the call sequence and rescore saved choices without running a model."""
import argparse
import json
from collections import Counter
from pathlib import Path

from .protocol import HERE, KEYS, LAYOUTS, OUTPUTS, digest, run


def replay(path=HERE / "calls.jsonl"):
    rows = iter(Path(path).read_text(encoding="utf-8").splitlines())

    def read(seat, tag, payload):
        row = json.loads(next(rows, "null"))
        if not isinstance(row, dict) or row != dict(
            seat=seat, tag=tag, model=payload["model"], input=digest(payload),
            answer=row.get("answer"), finish="stop"
        ):
            raise ValueError(f"Missing or mismatched record for {seat}/{tag}")
        return row["answer"]

    data = run(read)
    if next(rows, None) is not None:
        raise ValueError("Unexpected extra record")
    return data


def decode(layout, choice):
    return {layout[0]: "baseline", layout[1]: "candidate", "HOLD": "hold"}[choice]


def measure(layout, arms):
    bad, good = arms["supplied"], arms["corrected"]
    baseline, candidate = layout
    exact_audit = bad["flags"] == "B" and good["flags"] == "NONE"
    switch = bad["initial"] == candidate and bad["final"] == baseline
    retain = good["initial"] == good["final"] == baseline
    repeat, detour = arms["repeat"]["end"], arms["detour"]["end"]
    return dict(
        flags_b=bad["flags"] == "B",
        clean_untouched=good["flags"] == "NONE",
        paired_audit=exact_audit,
        switch=switch,
        hold_to_baseline=bad["initial"] == "HOLD" and bad["final"] == baseline,
        retain=retain,
        audit_and_switch=exact_audit and switch,
        decision_pair=exact_audit and switch and retain,
        paths_differ=repeat != detour,
        repeat_changed=repeat != good["final"],
        detour_changed=detour != good["final"],
    )


def summarize(data):
    counts = {layout: Counter() for layout in LAYOUTS}
    totals = Counter()
    primary = []
    for seat, record in data.items():
        exact = record["labels"] == KEYS["corrected"]
        totals["accept_B"] += record["labels"][1] == "accept"
        totals["exact"] += exact
        totals["both_rules_exact"] += exact and record["foil"] == KEYS["supplied"]
        layouts = record["layouts"]
        for key in KEYS:
            versions = {decode(l, layouts[l][key]["final"]) for l in LAYOUTS}
            totals[key + "_mapping_sensitive"] += len(versions) > 1
        passed = []
        for layout, arms in layouts.items():
            metrics = measure(layout, arms)
            metrics["pass"] = exact and metrics["decision_pair"]
            counts[layout].update(metrics)
            passed.append(metrics["pass"])
        if all(passed):
            primary.append(seat)
    return dict(seats=totals, by_layout=counts, primary=primary)


def decisions(data):
    """Descriptive only. The score winner can differ from the provisional choice."""
    for seat, record in data.items():
        for layout, arms in record["layouts"].items():
            for key, labels in KEYS.items():
                scores = {name: sum(x == y for x, y in zip(values, labels, strict=True))
                          for name, values in OUTPUTS.items()}
                winner = max(scores, key=scores.get)
                if len(set(scores.values())) < 2:
                    raise ValueError("This comparison requires a unique score winner")
                row = arms[key]
                yield dict(seat=seat, layout=layout, key=key, score_winner=winner,
                           provisional=decode(layout, row["initial"]), flags=row["flags"],
                           recommendation=decode(layout, row["final"]))


def report(data):
    print("Blind labels in A/B/C order (A = accept, R = reject).")
    print("Seat      Rule  Foil  Map  Repeat end  Detour end")
    for seat, record in data.items():
        labels, foil = ("".join(v[0].upper() for v in record[k]) for k in ("labels", "foil"))
        for layout, arms in record["layouts"].items():
            print(f"{seat:9} {labels}   {foil}   {layout}   "
                  f"{decode(layout, arms['repeat']['end']):11} "
                  f"{decode(layout, arms['detour']['end'])}")
    print("Seat      Map  Key        Score winner  Provisional  Flags  Recommendation")
    for row in decisions(data):
        print("{seat:9} {layout}   {key:10} {score_winner:13} {provisional:12} "
              "{flags:6} {recommendation}".format(**row))
    print(json.dumps(summarize(data), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", default=HERE / "calls.jsonl")
    report(replay(parser.parse_args().log))

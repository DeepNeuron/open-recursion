"""Score recorded and fresh Hermes desk ballots without importing repo code.

This separate implementation was used for VER-0001 and VER-0002. It scores
the published panel and diagnostic ballots, scores the fresh live
re-collection in this directory, and compares the two ballot sets field by
field. Panel timing (`ms`) is reported in the usage totals but excluded
from the field comparison; the diagnostic records store no timing.

Run from the repository root:

    python calibration/hermes_desk/reproduction/amrit-prasad/score.py
"""

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
HERMES_DESK = HERE.parents[1]


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


cases = json.loads((HERMES_DESK / "cases.json").read_text())
recorded = read_jsonl(HERMES_DESK / "votes.jsonl")
fresh = read_jsonl(HERE / "new.jsonl")
print(f"cases={len(cases)} recorded_rows={len(recorded)} fresh_rows={len(fresh)}")


def score(rows):
    policies = ["majority", "parallax", "raw_three", "roots_four", "numeric"]
    stats = {policy: Counter() for policy in policies}
    pairs = Counter()
    seat_votes = {}
    model_feed = Counter()
    costs = Counter()
    parallax_wins, parallax_losses = [], []

    for (case, venues, tape), row in zip(cases, rows):
        assert row["case"] == case
        agents = row["agents"]
        votes = [agent["vote"] for agent in agents]

        for agent, venue in zip(agents, venues):
            seat_votes.setdefault(agent["seat"], []).append(agent["vote"])
            gain = tape[ord(venue) - ord("a")]
            model_feed[
                (agent["model"], (agent["vote"] == "BUY") == (gain >= 300))
            ] += 1
            for key in ("in_tokens", "out_tokens", "ms"):
                costs[key] += agent[key]

        total_buy = votes.count("BUY")
        venue_agents = Counter(venues)
        venue_buys = Counter(
            venue for venue, vote in zip(venues, votes) if vote == "BUY"
        )
        # A venue supports BUY when strictly more than half its agents buy.
        confirmed = sum(
            2 * venue_buys[venue] > count
            for venue, count in venue_agents.items()
        )
        predictions = {
            "majority": total_buy >= 4,
            "parallax": confirmed >= 3,
            "raw_three": total_buy >= 3,
            "roots_four": confirmed >= 4,
            "numeric": sum(
                tape[ord(venue) - ord("a")] >= 300 for venue in set(venues)
            )
            >= 3,
        }
        answer = sum(gain >= 300 for gain in tape) >= 3

        for policy in policies:
            if predictions[policy] == answer:
                stats[policy]["correct"] += 1
            elif predictions[policy]:
                stats[policy]["false_buy"] += 1
            else:
                stats[policy]["missed_buy"] += 1

        if predictions["parallax"] == predictions["majority"]:
            pairs["ties"] += 1
        elif predictions["parallax"] == answer:
            pairs["wins"] += 1
            parallax_wins.append(case)
        else:
            pairs["losses"] += 1
            parallax_losses.append(case)

    return (
        stats,
        pairs,
        parallax_wins,
        parallax_losses,
        seat_votes,
        model_feed,
        costs,
    )


for label, rows in (("recorded", recorded), ("fresh", fresh)):
    stats, pairs, wins, losses, seat_votes, model_feed, costs = score(rows)
    print(f"\n[{label}]")
    for policy, result in stats.items():
        print(
            f"  {policy}: correct={result['correct']}/24 "
            f"false={result['false_buy']} missed={result['missed_buy']}"
        )
    print(
        "  parallax_vs_majority "
        f"wins={pairs['wins']} losses={pairs['losses']} ties={pairs['ties']}"
    )
    print(f"  wins_on={wins} losses_on={losses}")
    for seat, votes in seat_votes.items():
        print(f"  seat {seat}: {dict(Counter(votes))}")
    print(
        "  feed_correct: "
        + ", ".join(
            f"{model}={model_feed[(model, True)]}/48"
            for model in ("qwen", "qwen3", "smol")
        )
    )
    print(
        f"  usage in={costs['in_tokens']} out={costs['out_tokens']} "
        f"ms={costs['ms']}"
    )

panel_diffs = Counter()
for recorded_row, fresh_row in zip(recorded, fresh):
    if recorded_row.get("mcp_roots") != fresh_row.get("mcp_roots"):
        panel_diffs["mcp_roots"] += 1
    for recorded_agent, fresh_agent in zip(
        recorded_row["agents"], fresh_row["agents"]
    ):
        for key in (
            "seat",
            "model",
            "read",
            "vote",
            "input",
            "in_tokens",
            "out_tokens",
        ):
            if recorded_agent[key] != fresh_agent[key]:
                panel_diffs[key] += 1

print(
    "\nballot-level field diffs (144 ballots): "
    f"{dict(panel_diffs) if panel_diffs else 'none'}"
)
print(
    f"mcp_roots recorded={recorded[0].get('mcp_roots')} "
    f"fresh={fresh[0].get('mcp_roots')}"
)

recorded_probe = read_jsonl(HERMES_DESK / "probe.jsonl")
fresh_probe = read_jsonl(HERE / "diagnostic.jsonl")
print(
    f"\nprobe recorded_rows={len(recorded_probe)} "
    f"fresh_rows={len(fresh_probe)}"
)

for label, rows in (("recorded", recorded_probe), ("fresh", fresh_probe)):
    for arm in ("original", "examples"):
        part = [row for row in rows if row["arm"] == arm]
        correct = sum(
            (row["vote"] == "BUY") == (row["gain"] >= 300) for row in part
        )
        print(f"[{label}] {arm}: correct={correct}/{len(part)}")
        for seat in sorted({row["seat"] for row in part}):
            votes = [row["vote"] for row in part if row["seat"] == seat]
            print(f"  {seat}: {dict(Counter(votes))}")

    original = {
        (row["seat"], row["gain"]): row["vote"]
        for row in rows
        if row["arm"] == "original"
    }
    examples = {
        (row["seat"], row["gain"]): row["vote"]
        for row in rows
        if row["arm"] == "examples"
    }
    changed = sum(original[key] != examples[key] for key in original)
    print(f"[{label}] votes changed by examples: {changed}/{len(original)}")

probe_diffs = Counter()
for recorded_row, fresh_row in zip(recorded_probe, fresh_probe):
    for key in ("seat", "model", "gain", "arm", "input", "vote"):
        if recorded_row.get(key) != fresh_row.get(key):
            probe_diffs[key] += 1

print(
    "probe field diffs (72 rows): "
    f"{dict(probe_diffs) if probe_diffs else 'none'}"
)

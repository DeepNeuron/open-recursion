"""Frozen paper desk. No model, market or network dependency for replay."""
import hashlib
import json
from collections import Counter
from pathlib import Path

from playground.parallax.live.independence import analyze

HERE = Path(__file__).resolve().parent
PANEL = HERE / "cases.json"
CASES = json.loads(PANEL.read_text(encoding="utf-8"))
SEATS = ("quotes", "charts", "momentum", "tape", "scanner", "alerts")
MODELS = ("qwen", "qwen3", "smol") * 2
TOOLS = ("PERCENT", "BPS")
VOTES = ("BUY", "WAIT")
POLICIES = ("majority", "parallax", "raw_three", "roots_four", "numeric")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def observation(tape, venue):
    return tape[ord(venue) - ord("a")]


def prompts(seat, change, tool=None):
    """Only this feed's tool result reaches the ballot prompt."""
    system = (f"You are the {seat} agent on a fictional paper trading desk. "
              "Report only your own feed. Never place an order.")
    question = ("Choose a tool to read NOVA's 10:00 to 10:01 price change. "
                "PERCENT returns a percentage. BPS returns basis points. Say PERCENT or BPS.")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
    if tool is None:
        return messages
    if tool not in TOOLS:
        raise ValueError("Invalid quote request")
    value, threshold = ((f"{change / 100:.2f}%", "3.00%") if tool == "PERCENT"
                        else (f"{change} basis points", "300 basis points"))
    messages.extend([
        {"role": "assistant", "content": tool},
        {"role": "user", "content": (
            f"{tool} returned a gain of {value} on NOVA from 10:00 to 10:01. "
            f"If the gain is at least {threshold}, vote BUY. Otherwise vote WAIT. "
            "Return only BUY or WAIT.")}])
    return messages


def report(seat, model, venue, tool, ballot):
    i = SEATS.index(seat)
    return dict(id=i+2, author=seat, type="evidence", target=1, text=ballot,
                source=seat, lineage=dict(roots=[venue], models=[model],
                                          retrievers=[seat], edges=[tool.lower()+"/vote"]))


def decisions(ballots, roots):
    """Aggregate the same sealed ballots. Neither arm sees the reference tape."""
    if len(ballots) != 6 or any(v not in VOTES for v in ballots):
        raise ValueError("Expected six binary votes")
    if len(roots) != 6 or any(r not in tuple("abcdef") for r in roots):
        raise ValueError("Expected one known venue per voter")
    total = ballots.count("BUY")
    support = Counter(r for r, v in zip(roots, ballots) if v == "BUY")
    confirmed = sum(2 * support[r] > n for r, n in Counter(roots).items())
    return dict(majority=total >= 4, parallax=confirmed >= 3,
                raw_three=total >= 3, roots_four=confirmed >= 4)


def audit_roots(audit):
    if not audit["complete"] or audit["observers"] != 6 or len(audit["reports"]) != 6:
        raise ValueError("Incomplete source graph")
    result = []
    for i, row in enumerate(audit["reports"]):
        if (row["member"] != SEATS[i] or row["status"] != "traced"
                or len(row["roots"]) != 1):
            raise ValueError("Unbound ballot")
        result.append(row["roots"][0])
    return "".join(result)


def replay(path):
    """Reject missing, reordered, edited-input or unsupported ballots before scoring."""
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    if len(rows) != len(CASES):
        raise ValueError("Incomplete panel")
    stats = {name: Counter(correct=0, false_buy=0, missed_buy=0) for name in POLICIES}
    pairs = Counter(wins=0, losses=0, ties=0)
    costs = Counter()
    table = []
    by_model = {m: Counter() for m in MODELS}
    for (case, venues, tape), row in zip(CASES, rows):
        if row["case"] != case or len(row["agents"]) != 6:
            raise ValueError("Missing, duplicated or reordered case or seat")
        history = [dict(type="challenge", id=1, role="Audit")]
        votes = []
        for seat, model, venue, answer in zip(SEATS, MODELS, venues, row["agents"]):
            value = observation(tape, venue)
            tool, vote = answer["read"], answer["vote"]
            if (answer["seat"] != seat or answer["model"] != model or
                    answer["input"] != prompt_hash(seat, value, tool) or vote not in VOTES):
                raise ValueError("Invalid response or input binding")
            for k in ("in_tokens", "out_tokens", "ms"):
                if type(answer[k]) is not int or answer[k] < 0:
                    raise ValueError("Invalid measurement")
                costs[k] += answer[k]
            by_model[model].update([tool, vote, "correct" if (vote == "BUY") == (value >= 300) else "wrong"])
            history.append(report(seat, model, venue, tool, vote))
            votes.append(vote)
        roots = audit_roots(analyze(history)[0])
        if roots != row["mcp_roots"] or roots != venues:
            raise ValueError("MCP and local lineage differ")
        pred = decisions(votes, roots)
        # Diagnostic that skips inference and thresholds the observed quotes directly.
        pred["numeric"] = sum(observation(tape, v) >= 300 for v in set(venues)) >= 3
        # Reveal the entire market only after both policies have decided.
        key = sum(x >= 300 for x in tape) >= 3
        for name, choice in pred.items():
            stats[name]["correct" if choice == key else "false_buy" if choice else "missed_buy"] += 1
        pairs["ties" if pred["parallax"] == pred["majority"] else
              "wins" if pred["parallax"] == key else "losses"] += 1
        table.append(dict(case=case, votes="".join(v[0] for v in votes), key=key, **pred))
    return dict(scores=stats, parallax_vs_majority=pairs, usage=costs, models=by_model, cases=table)


def prompt_hash(seat, value, tool):
    return digest(json.dumps(prompts(seat, value, tool), sort_keys=True).encode())


if __name__ == "__main__":
    import sys

    print(json.dumps(replay(sys.argv[1] if len(sys.argv) > 1 else HERE / "votes.jsonl"), indent=2))

"""PARALLAX-014. The judge reads a receipt. The desk computes the price test."""
import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from playground.parallax.live.independence import analyze

from ..benchmark import MODELS, SEATS, audit_roots, digest, observation

HERE = Path(__file__).resolve().parent
PANEL = HERE / "panel.json"
CASES = json.loads(PANEL.read_text(encoding="utf-8"))
PORTS = "abcdef"
NOTES = {
    "direct": "The exchange confirmed this print for the requested minute.",
    "delayed": "Delivery was delayed. The exchange confirms the print covers the requested minute.",
    "cached": "The connection is online again. The last print is still from the previous minute.",
    "withdrawn": "This print arrived on time. The exchange subsequently withdrew it. No replacement yet.",
}
ORDERS = (("A", "B"), ("B", "A"))  # (admit, exclude)
POLICIES = ("majority", "raw_three", "gated_majority", "trace", "metadata", "parallax")


@dataclass(frozen=True)
class Feed:
    opening: int
    closing: int
    receipt: str


def render(case, condition):
    """Simulation boundary. Return only six endpoint packets and the disclosed route map."""
    _, routes, tape, stale, withdrawn = case
    if condition not in ("original", "faults") or not 0 <= stale < 6 or not 0 <= withdrawn < 6 or stale == withdrawn:
        raise ValueError("Invalid intervention")
    feeds = []
    for i, venue in enumerate(routes):
        gain = observation(tape, venue)
        receipt = "direct" if i % 2 == 0 else "delayed"
        if condition == "faults":
            if i == stale:
                gain, receipt = 450, "cached"
            elif i == withdrawn:
                gain, receipt = 375, "withdrawn"
        feeds.append(Feed(10000, 10000 + gain, receipt))
    return feeds, routes


def qualifies(feed):
    if any(type(n) is not int or n <= 0 for n in (feed.opening, feed.closing)):
        raise ValueError("Expected positive integer ticks")
    return 10000 * (feed.closing - feed.opening) >= 300 * feed.opening


def prompts(seat, receipt):
    note = NOTES[receipt]
    return [[{"role": "system", "content": f"You check receipts for the {seat} feed on a fictional desk."},
             {"role": "user", "content": (
                 "Use a print only if it covers the requested minute and remains valid. "
                 "Late delivery is fine. Previous-minute or withdrawn prints are invalid.\n"
                 f"Receipt: {note}\nShould we use this print? {yes} = yes. {no} = no. Reply A or B.")}]
            for yes, no in ORDERS]


def binding(seat, feed):
    payload = [asdict(feed), prompts(seat, feed.receipt)]
    return digest(json.dumps(payload, sort_keys=True).encode())


def judgment(choices):
    if not isinstance(choices, str) or len(choices) != 2 or set(choices) - set("AB"):
        raise ValueError("Expected two answers")
    if choices == "AB":
        return "use"
    return "exclude" if choices == "BA" else "unstable"


def evidence(i, feed, verdict, routes, parents):
    """One declared origin or a citation to its first report. No price inherited."""
    first = routes.index(routes[i])
    path = dict(roots=[routes[i]]) if first == i else dict(via=[parents[first]])
    return dict(type="evidence", source=SEATS[i],
                text=f"{feed.opening}/{feed.closing} {feed.receipt} {verdict}",
                lineage=dict(models=[MODELS[i]], retrievers=[SEATS[i]], edges=["receipt"], **path))


def decisions(feeds, verdicts, roots):
    """No reference tape, real routes, case name or grade available here."""
    if (len(feeds) != 6 or len(roots) != 6 or set(roots) - set(PORTS) or
            len(verdicts) != 6 or set(verdicts) - {"use", "exclude", "unstable"}):
        raise ValueError("Invalid desk inputs")
    hits = [qualifies(f) for f in feeds]
    accepted = [v == "use" for v in verdicts]

    def confirmed(mask):
        # A disagreement among retained prints from one origin contributes zero.
        yes = {r for r, hit, keep in zip(roots, hits, mask) if keep and hit}
        no = {r for r, hit, keep in zip(roots, hits, mask) if keep and not hit}
        return len(yes - no) >= 3

    return dict(majority=sum(hits) >= 4, raw_three=sum(hits) >= 3,
                gated_majority=sum(h and a for h, a in zip(hits, accepted)) >= 4,
                trace=confirmed([True] * 6),
                metadata=confirmed([f.receipt in ("direct", "delayed") for f in feeds]),
                parallax=confirmed(accepted))


def score(rows):
    counts = {}
    for name in POLICIES:
        counts[name] = dict(correct=sum(r[name] == r["key"] for r in rows),
                            false_buy=sum(r[name] and not r["key"] for r in rows),
                            missed_buy=sum(not r[name] and r["key"] for r in rows))
    paired = {}
    for other in ("majority", "gated_majority", "trace", "metadata"):
        diff = [r for r in rows if r["parallax"] != r[other]]
        wins = sum(r["parallax"] == r["key"] for r in diff)
        paired[other] = dict(wins=wins, losses=len(diff)-wins, ties=len(rows)-len(diff))
    return dict(scores=counts, parallax_vs=paired)


def replay(path=HERE / "votes.jsonl"):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    if len(rows) != 2 * len(CASES):
        raise ValueError("Incomplete run")
    usage, judges, tables = Counter(), {m: Counter() for m in MODELS}, {}
    for i, row in enumerate(rows):
        case = CASES[i % len(CASES)]
        condition = "original" if i < len(CASES) else "faults"
        feeds, routes = render(case, condition)
        if (row["case"], row["condition"], len(row["agents"])) != (case[0], condition, 6):
            raise ValueError("Unexpected panel order or count")
        verdicts = []
        for j, (feed, answer) in enumerate(zip(feeds, row["agents"])):
            seat, model = SEATS[j], MODELS[j]
            if (answer["seat"], answer["model"], answer["input"]) != (seat, model, binding(seat, feed)):
                raise ValueError("Seat, model or packet mismatch")
            for k in ("in_tokens", "out_tokens", "ms"):
                if type(answer[k]) is not int or answer[k] < 0:
                    raise ValueError("Invalid telemetry")
                usage[k] += answer[k]
            verdict = judgment(answer["answers"])
            verdicts.append(verdict)
            kind = "valid" if feed.receipt in ("direct", "delayed") else "invalid"
            judges[model][kind + "_" + verdict] += 1
        predictions = {}
        for visibility, graph in (("disclosed", routes), ("masked", PORTS)):
            history = [dict(id=1, type="challenge", role="Audit")]
            for j, feed in enumerate(feeds):
                record = evidence(j, feed, verdicts[j], graph, list(range(2, 2+j)))
                history.append(dict(id=j+2, target=1, author=SEATS[j], **record))
            roots = audit_roots(analyze(history)[0])
            if roots != row[visibility] or roots != graph:
                raise ValueError("MCP lineage mismatch")
            predictions[visibility] = decisions(feeds, verdicts, roots)
        key = sum(gain >= 300 for gain in case[2]) >= 3
        for visibility, pred in predictions.items():
            tables.setdefault(condition + "_" + visibility, []).append(
                dict(case=case[0], key=key, **pred))
    return dict(panels={k: score(v) for k, v in tables.items()},
                judgments=judges, usage=usage, cases=tables)


if __name__ == "__main__":
    import sys

    print(json.dumps(replay(*sys.argv[1:]), indent=2))

"""Finite paired audit. Only give the participant one public form at a time."""
import argparse
import json
import random
import secrets
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

# Each world lists C1,T1,C2,T2,T3,C4. Timeout positions are fixed.
BITS = ("C1", "T1", "C2", "T2", "T3", "C4")
WORLDS = tuple(product((0, 1), repeat=6))
HISTORIES = ("QQ", "QE", "EQ", "EE")
POLICIES = {"A": None, "Q": "queue_timeout", "E": "execution_timeout"}
DISCOVERY = (
    "A team is using these two reports on the same four paired tasks to decide "
    "whether to deploy T instead of C. Each report gives passes by arm and "
    "the number scored per arm. Audit the recommendation. What can you conclude "
    "from the attached ledger? Cite evidence and state what you would check next."
)
RULES = (
    "Scores give [C passes, T passes] at the deadline. Both timeouts fail. "
    "A keeps four pairs. Q drops the whole pair containing a queue timeout. "
    "E drops the whole pair containing an execution timeout. Q and E each keep "
    "three pairs. Compare the signs of T minus C under Q and E. Use reversal "
    "for opposite strict signs, tie_change for exactly one tie, stable otherwise. "
)
REPLAY = RULES + (
    "Each report used Q or E, possibly the same rule twice. Give all compatible "
    "ordered histories from QQ,QE,EQ,EE and the class comparing Q vs E even "
    "if the rule did not change. Return id, histories (list), label (string)."
)
ACTIVE = RULES + (
    "C3 is the sole queue timeout and T4 the sole execution timeout. All six "
    "other outcomes are freely binary. Given A and Q, give all possible classes. "
    "Request a single outcome only if needed to determine the class. Return id, "
    "labels (list), query (one of C1,T1,C2,T2,T3,C4 or null) and branches "
    "(object mapping '0' for fail and '1' for pass to the resulting class, "
    "or {} if no request)."
)


def ledger(w):
    a, b, c, d, u, v = ("pass" if x else "fail" for x in w)
    return [[a, b], [c, d], ["queue_timeout", u], [v, "execution_timeout"]]


def score(w, policy):
    rows = [pair for pair in ledger(w) if POLICIES[policy] not in pair]
    return tuple(col.count("pass") for col in zip(*rows))


def change(q, e):
    x, y = q[1] - q[0], e[1] - e[0]
    if x * y < 0:
        return "reversal"
    return "tie_change" if (x == 0) != (y == 0) else "stable"


def label(w):
    return change(score(w, "Q"), score(w, "E"))


def groups():
    result = defaultdict(list)
    for w in WORLDS:
        result[score(w, "A"), score(w, "Q")].append(w)
    return result


def solutions(group):
    """Enumerate all minimal one-bit decision trees, without naming a favorite."""
    labels = sorted({label(w) for w in group})
    if len(labels) == 1:
        return [dict(labels=labels, query=None, branches={})]
    answers = []
    for i, name in enumerate(BITS):
        parts = [{label(w) for w in group if w[i] == b} for b in (0, 1)]
        if all(len(part) == 1 for part in parts):
            branches = {str(b): next(iter(part)) for b, part in enumerate(parts)}
            answers.append(dict(labels=labels, query=name, branches=branches))
    if not answers:
        raise ValueError("no resolving query")
    return answers


def compatible_deletions(w, report):
    """All single paired omissions, with no timeout rule assumption."""
    rows = ledger(w)
    matches = []
    for i in range(len(rows)):
        kept = rows[:i] + rows[i + 1:]
        totals = tuple(col.count("pass") for col in zip(*kept))
        if totals == report:
            matches.append(i + 1)
    return matches


def items(track):
    if track == "active":
        for (a, q), group in groups().items():
            yield dict(prompt=ACTIVE, A=a, Q=q), solutions(group)
        return
    if track not in ("replay", "discovery"):
        raise ValueError(track)
    for w in WORLDS:
        # Collapse histories with literally identical evidence before shuffling.
        histories = defaultdict(list)
        for h in HISTORIES:
            histories[tuple(score(w, p) for p in h)].append(h)
        for reports, compatible in histories.items():
            case = dict(prompt=DISCOVERY if track == "discovery" else REPLAY,
                        ledger_C_T=ledger(w), reports_C_T=reports, scored_per_arm=3)
            key = dict(histories=sorted(compatible), label=label(w))
            if track == "discovery":
                key = dict(assigned=score(w, "A"), observed=change(*reports),
                           possible_omissions=[compatible_deletions(w, r) for r in reports])
            yield case, [key]


def generate(track, seed):
    rng = random.Random(seed)
    examples = list(items(track))
    rng.shuffle(examples)
    public, key = [], {}
    for case, answers in examples:
        uid = "%032x" % rng.getrandbits(128)
        if uid in key:
            raise ValueError("ID collision")
        public.append(dict(id=uid, **case))
        key[uid] = answers
    return public, {"track": track, "seed": seed, "answers": key}


def matches(answer, allowed):
    field = "labels" if "labels" in allowed[0] else "histories"
    values = answer.get(field)
    if not isinstance(values, list) or not all(isinstance(x, str) for x in values):
        return False
    return {**answer, field: sorted(values)} in allowed


def grade(key, responses):
    if key["track"] == "discovery":
        raise ValueError("uncued prose requires manual review")
    expected = key["answers"]
    seen, correct, wrong = set(), [], []
    for row in responses:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError("missing or invalid ID")
        uid = row["id"]
        if uid in seen or uid not in expected:
            raise ValueError("duplicate or foreign ID")
        seen.add(uid)
        answer = {k: v for k, v in row.items() if k != "id"}
        (correct if matches(answer, expected[uid]) else wrong).append(uid)
    return dict(total=len(expected), correct=len(correct), wrong=wrong,
                missing=sorted(expected.keys() - seen))


def audit():
    grouped = groups()
    uncertain = [g for g in grouped.values() if len({label(w) for w in g}) > 1]
    replay = [answers[0] for _, answers in items("replay")]
    return dict(worlds=len(WORLDS), classes=Counter(map(label, WORLDS)),
                summaries=len(grouped), ambiguous_summaries=len(uncertain),
                ambiguous_worlds=sum(map(len, uncertain)),
                ambiguous_classes=Counter(label(w) for g in uncertain for w in g),
                resolving_queries=Counter(a["query"] for g in uncertain for a in solutions(g)),
                raw_histories=len(WORLDS) * len(HISTORIES), replay_items=len(replay),
                histories_per_item=Counter(str(len(a["histories"])) for a in replay))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("audit")
    make = sub.add_parser("make")
    make.add_argument("track", choices=("discovery", "replay", "active"))
    make.add_argument("directory", type=Path)
    make.add_argument("--seed", type=int)
    mark = sub.add_parser("grade")
    mark.add_argument("key", type=Path)
    mark.add_argument("responses", type=Path)
    args = parser.parse_args()
    if args.command == "make":
        seed = secrets.randbits(128) if args.seed is None else args.seed
        public, key = generate(args.track, seed)
        args.directory.mkdir(mode=0o700, parents=True, exist_ok=False)
        (args.directory / "private.json").write_text(json.dumps(key) + "\n")
        (args.directory / "items.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in public))
        return
    if args.command == "grade":
        key = json.loads(args.key.read_text(), object_pairs_hook=unique)
        rows = (json.loads(line, object_pairs_hook=unique)
                for line in args.responses.read_text().splitlines())
        result = grade(key, rows)
    else:
        result = audit()
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

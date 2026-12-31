"""An offline notebook for one fixed-word dialogue. All bit strings are low bit first."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path

SCHEMA = "agpi-zero-005/v1"


def bits(value, size):
    if type(value) is not str or len(value) != size or not value or set(value) - set("01"):
        raise ValueError("expected a nonempty binary string of the declared width")
    return value


def label(text):
    if type(text) is not str or not text.strip():
        raise ValueError("source required")
    return text


def assess(guesses, replies):
    """Only the observed transcript enters this decision. Never pass the target."""
    n = len(guesses)
    bits(guesses, n)
    bits(replies, n+2)
    draft = "".join(g if r == "1" else str(1-int(g)) for g, r in zip(guesses, replies))
    # For a first difference at i, the i-th data reply is false and all
    # subsequent prefix questions (including checks) must truthfully get no.
    costs = [0]*n
    need = 1 + replies[n:].count("1")
    for i in reversed(range(n)):
        costs[i] = need
        need += replies[i] == "1"
    cut = next((i for i, c in enumerate(costs) if c <= 2), n)
    return draft, costs, cut


def diagnose(draft, replies, reference):
    """Conditional on a separately supplied reference. IDs start at one."""
    n = len(draft)
    bits(reference, n)
    bits(replies, n+2)
    j = next((i for i in range(n) if draft[i] != reference[i]), n)
    if j == n:
        return [i+1 for i in range(n, n+2) if replies[i] == "0"]
    return [j+1] + [i+1 for i in range(j+1, n+2) if replies[i] == "1"]


def capture(source, guesses, replies):
    draft, costs, cut = assess(guesses, replies)
    n = len(draft)
    steps = []
    for i, g in enumerate(guesses):
        steps.append(dict(id=i+1, question=draft[:i]+g, reply=int(replies[i]),
                          rule="keep" if replies[i] == "1" else "flip",
                          draft_bit=int(draft[i]), errors_if_first_difference=costs[i]))
    for i in (n, n+1):
        steps.append(dict(id=i+1, question=draft, reply=int(replies[i]), rule="check"))
    denials = [i+1 for i in (n, n+1) if replies[i] == "0"]
    return dict(schema=SCHEMA, kind="observation", source=label(source),
                assumptions=["one fixed word", "low bits first", "all words possible"],
                guesses=guesses, replies=replies, steps=steps, draft=draft,
                refuted_without_budget=["all replies true"] if denials else [],
                reason="honest data force the draft, yet a check denies it" if denials else
                       "the draft explains every reply",
                denying_checks=denials, minimum_errors=min(len(denials), 3-len(denials)),
                false_reply_ids_forced=[], budget=2, active_prefix=draft[:cut],
                possible_words=1 << (n-cut), withheld=n-cut)


def review(first, source, reference):
    """A reference is an explicit assumption. It never overwrites an observation."""
    draft = first["draft"]
    bad = diagnose(draft, first["replies"], reference)
    evidence = []
    for i in bad:
        step = first["steps"][i-1]
        q = step["question"]
        evidence.append(dict(step=i, question=q, received=step["reply"],
                             expected=int(reference.startswith(q)),
                             reference_prefix=reference[:len(q)]))
    return dict(schema=SCHEMA, kind="conditional_review", source=label(source),
                reference=reference, observation=1, false_if_reference_correct=evidence,
                draft_bits_refuted=[i+1 for i, b in enumerate(draft) if b != reference[i]],
                budget_exceeded=len(bad)>2,
                prior_prefix_valid=reference.startswith(first["active_prefix"]))


def encode(event):
    return (json.dumps(event, sort_keys=True, separators=(",", ":"))+"\n").encode()


def receipt(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(raw, expected):
    if not raw or receipt(raw) != expected:
        raise ValueError("missing history or receipt mismatch")
    events = []
    for line in raw.splitlines(keepends=True):
        item = json.loads(line)
        if events:
            rebuilt = review(events[0], item["source"], item["reference"])
        else:
            rebuilt = capture(item["source"], item["guesses"], item["replies"])
        if encode(rebuilt) != line:
            raise ValueError("history does not replay")
        events.append(rebuilt)
    return events


def save(path, first):
    raw = encode(first)
    _load(raw, receipt(raw))
    with Path(path).open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    return receipt(raw)


def recall(path, expected):
    with Path(path).open("rb") as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        return _load(f.read(), expected)


def status(path, expected):
    """Conservative read view. A challenge is never an automatic replacement."""
    first, *later = recall(path, expected)
    challenged = any(e["budget_exceeded"] for e in later)
    disputed = len({e["reference"] for e in later}) > 1
    return dict(source=first["source"], observation=1, reviews=len(later),
                fixed_word_contradiction=bool(first["refuted_without_budget"]),
                budget_challenged=challenged, conflicting_references=disputed,
                available_prefix="" if challenged or disputed else first["active_prefix"],
                requires_review=challenged or disputed)


def append(path, expected, source, reference):
    with Path(path).open("r+b") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        raw = f.read()
        events = _load(raw, expected)
        line = encode(review(events[0], source, reference))
        f.seek(0, os.SEEK_END)
        f.write(line)
        f.flush()
        os.fsync(f.fileno())
    return receipt(raw+line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("record", "recall", "review", "status"):
        cmd = sub.add_parser(action)
        cmd.add_argument("path")
        if action != "record":
            cmd.add_argument("receipt")
        if action in ("record", "review"):
            cmd.add_argument("source")
        if action == "record":
            cmd.add_argument("guesses")
            cmd.add_argument("replies", help="data then both checks, 1=yes and 0=no")
        if action == "review":
            cmd.add_argument("reference")
    a = parser.parse_args()
    try:
        if a.action == "record":
            print(save(a.path, capture(a.source, a.guesses, a.replies)))
        elif a.action == "review":
            print(append(a.path, a.receipt, a.source, a.reference))
        elif a.action == "status":
            print(json.dumps(status(a.path, a.receipt), indent=2))
        else:
            print(json.dumps(recall(a.path, a.receipt), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

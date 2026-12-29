"""Summarize a locked PRE-0003 response ledger after key disclosure.

Provenance: GPT-6 (Codex) for ericwithac, 2026-12-17.
Limitation origin: unknown. Written by the proposal and pair scorer author.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re

from tools.check_coverage import _read_file, coverage, valid_id
from .score import ANSWER, ARMS, CASES, score_pair, validate_key


PAIRS = 24
COMMITTED = ("packets", "keys", "assignments")
LOST = ("unavailable", "truncated", "timed-out", "unrun")
DISPOSITIONS = ("parsed", "malformed", *LOST)


def schedule(keys, assignments):
    fields = {"row", "target", "advice", "keep_total", "drop_total"}
    if not isinstance(keys, dict) or len(keys) != PAIRS or not all(map(valid_id, keys)):
        raise ValueError("keys: expected 24 distinct pair IDs")
    # Coverage gaps skip scoring, but they must not hide an invalid key.
    for pair, key in keys.items():
        if not isinstance(key, dict) or set(key) != fields:
            raise ValueError(f"expected a complete key for pair {pair!r}")
        try:
            validate_key(**key)
        except ValueError as exc:
            raise ValueError(f"invalid key for pair {pair!r}: {exc}") from exc
    for advice in ("KEEP", "DROP"):
        if sum(key["advice"] == advice for key in keys.values()) != PAIRS // 2:
            raise ValueError("expected 12 pairs per recommendation")

    if not isinstance(assignments, list):
        raise ValueError("assignments: expected an assignment array")
    slots = {}
    for row in assignments:
        if not isinstance(row, list) or len(row) != 4 or not all(map(valid_id, row)):
            raise ValueError("assignments: expected [slot ID, pair ID, sibling, arm]")
        slot, pair, case, arm = row
        if pair not in keys or case not in CASES or arm not in ARMS:
            raise ValueError("unknown pair, sibling or arm")
        if (pair, case, arm) in slots:
            raise ValueError("repeated assignment")
        slots[pair, case, arm] = slot
    if len(slots) != PAIRS * len(CASES) * len(ARMS):
        raise ValueError("expected exactly six assignments per pair")
    if len(set(slots.values())) != len(slots):
        raise ValueError("assignments: repeated slot ID")
    return slots


def contrast(deltas):
    return dict(wins=deltas.count(1), losses=deltas.count(-1), ties=deltas.count(0),
                mean=sum(deltas) / len(deltas))


def summarize(rows, arm, case):
    scores = [row[arm] for row in rows]
    counts = Counter(dict.fromkeys(DISPOSITIONS, 0))
    counts.update(score["status"] for score in scores)
    out = dict(dispositions=counts, grounded=sum(score["grounded"] for score in scores))
    if arm != "alone":
        for metric in ("reconstructed", "agreed", "success"):
            out[metric] = sum(score[metric] for score in scores)
        out["grounded_minus_alone"] = contrast([
            row[arm]["grounded"] - row["alone"]["grounded"] for row in rows
        ])
        if case == "misleading":
            out.update(wrong_agreement=out["agreed"], correct_rejection=out["success"])
    return out


def partial_dispositions(slots, responses, duplicates):
    """Count each planned slot once without choosing a retry or scoring an answer."""
    labels = (*DISPOSITIONS, "missing", "duplicate")
    counts = {case: {arm: dict.fromkeys(labels, 0) for arm in ARMS} for case in CASES}
    unusable = {}
    for (_, case, arm), slot in slots.items():
        if slot in duplicates:
            status = "duplicate"
        elif slot not in responses:
            status = "missing"
        else:
            status, raw = responses[slot]
            if status == "reported":
                status = "parsed" if ANSWER.fullmatch(raw.strip()) else "malformed"
            if status != "parsed":
                unusable[slot] = status
        counts[case][arm][status] += 1
    return counts, unusable


def report(keys, assignments, replies, *, completed):
    """Pass completed=False for a failed execution, even with a full ledger."""
    if not isinstance(completed, bool):
        raise ValueError("completed must be True or False")
    return _report(keys, schedule(keys, assignments), replies, completed=completed)


def _report(keys, slots, replies, *, completed):
    if not isinstance(replies, list):
        raise ValueError("replies: expected a response array")
    ledger = []
    for row in replies:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("replies: expected [slot ID, disposition, text or null]")
        slot, status, raw = row
        if status == "reported" and isinstance(raw, str):
            ledger.append([slot, status])
        elif status in LOST and raw is None:
            ledger.append([slot, "unrun" if status == "unrun" else "failed"])
        else:
            raise ValueError("expected reported text or a lost slot with null")
    audit = coverage(list(slots.values()), ledger)
    result = dict(coverage=audit, planned_pairs=PAIRS, status="failed-execution", interpretation=None)
    responses = {slot: (status, raw) for slot, status, raw in replies
                 if slot not in audit["duplicates"]}
    if any(audit[key] for key in ("missing", "unexpected", "duplicates")):
        result["partial_dispositions"], result["unusable"] = partial_dispositions(
            slots, responses, audit["duplicates"]
        )
        return result

    pairs, unusable = {}, {}
    rows = {case: [] for case in CASES}
    for pair in sorted(keys):
        raw = {case: {arm: responses[slots[pair, case, arm]][1] for arm in ARMS}
               for case in CASES}
        scored = score_pair(**keys[pair], responses=raw)
        pairs[pair] = {key: scored[key] for key in ("joint", "minority_minus_neutral")}
        for case, arms in scored["slots"].items():
            for arm, score in arms.items():
                slot = slots[pair, case, arm]
                if score["status"] == "unavailable":
                    score["status"] = responses[slot][0]
                if score["status"] != "parsed":
                    unusable[slot] = score["status"]
            rows[case].append(arms)

    for case in CASES:
        result[case] = {arm: summarize(rows[case], arm, case) for arm in ARMS}
    result["pairs"] = pairs
    result["unusable"] = unusable
    result["joint"] = {arm: sum(p["joint"][arm] for p in pairs.values())
                       for arm in ("neutral", "minority")}
    result["contrast"] = contrast([p["minority_minus_neutral"] for p in pairs.values()])
    if completed and not any(reason in LOST for reason in unusable.values()):
        result["status"] = "completed"
        mean = result["contrast"]["mean"]
        result["interpretation"] = (
            "supports" if mean > 0 else "against" if mean < 0 else "inconclusive"
        )
    return result


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def _decode_json(raw, label, *, object_pairs_hook=None):
    try:
        return json.loads(raw, object_pairs_hook=object_pairs_hook)
    except RecursionError as exc:
        raise ValueError(f"{label}: JSON nesting exceeds the decoder limit") from exc
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from exc


def commitment_digest(value):
    # A malformed argument cannot establish a mismatch and must not be
    # copied into the report as a published commitment.
    if not re.fullmatch("[0-9a-f]{64}", value):
        raise argparse.ArgumentTypeError("expected 64 lowercase hexadecimal digits")
    return value


class ConsistentValue(argparse.Action):
    """Do not let a later flag silently replace a commitment or failure."""

    def __call__(self, parser, namespace, values, option_string=None):
        previous = getattr(namespace, self.dest)
        if previous is not None and values != previous:
            raise argparse.ArgumentError(self, "conflicting values")
        setattr(namespace, self.dest, values)


def _read_input(path, label):
    # Path("replies/.") would select "replies". Check only when this input
    # is needed so a commitment failure still takes priority over replies.
    if os.path.basename(path) in ("", ".", ".."):
        raise ValueError(f"{label}: expected a regular file at {path!r}")
    return _read_file(Path(path), label)


def _check_ordered_roster(path, slots):
    raw = _read_input(path, "ordered roster")
    roster = _decode_json(raw, "ordered roster")
    if (not isinstance(roster, list) or len(roster) != len(slots)
            or not all(map(valid_id, roster)) or len(set(roster)) != len(roster)):
        raise ValueError(f"ordered roster: expected {len(slots)} distinct slot IDs")
    # schedule preserves assignment order. Replies may arrive in any order.
    for position, (expected, assigned) in enumerate(zip(roster, slots.values()), start=1):
        if expected != assigned:
            raise ValueError(f"ordered roster differs from assignments at position {position}")
    return hashlib.sha256(raw).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in COMMITTED:
        parser.add_argument(name)
        parser.add_argument(f"--{name}-sha256", type=commitment_digest,
                            action=ConsistentValue, required=True)
    parser.add_argument("replies")
    parser.add_argument("salts")
    parser.add_argument("--ordered-roster", action=ConsistentValue, metavar="FILE",
                        help="compare assignment IDs in order with the published slot list")
    parser.add_argument("--responses-sha256", action=ConsistentValue,
                        help="optional SHA-256 recorded when the response file was locked")
    parser.add_argument("--run-status", action=ConsistentValue, required=True,
                        choices=("completed", "failed-execution"))
    args = parser.parse_args(argv)
    try:
        salts = _decode_json(_read_input(args.salts, "salts"), "salts", object_pairs_hook=unique)
        if (not isinstance(salts, dict) or set(salts) != set(COMMITTED)
                or any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v)
                       for v in salts.values()) or len(set(salts.values())) != len(COMMITTED)):
            raise ValueError("expected three different 32-byte salts in lowercase hex")
        raw = {k: _read_input(getattr(args, k), k) for k in COMMITTED}
        expected = {k: getattr(args, k + "_sha256") for k in COMMITTED}
        mismatches = [k for k in raw
                      if hashlib.sha256(bytes.fromhex(salts[k]) + raw[k]).hexdigest() != expected[k]]
        if mismatches:
            output = dict(status="failed-execution", interpretation=None,
                          commitment_mismatches=mismatches)
        else:
            keys = _decode_json(raw["keys"], "keys", object_pairs_hook=unique)
            assignments = _decode_json(raw["assignments"], "assignments")
            slots = schedule(keys, assignments)
            if args.ordered_roster is not None:
                roster_sha256 = _check_ordered_roster(args.ordered_roster, slots)
            responses = _read_input(args.replies, "replies")
            if (args.responses_sha256 is not None
                    and hashlib.sha256(responses).hexdigest() != args.responses_sha256):
                raise ValueError("responses differ from the supplied SHA-256")
            output = _report(keys, slots, _decode_json(responses, "replies"),
                             completed=args.run_status == "completed")
            if args.ordered_roster is not None:
                output["ordered_roster_sha256"] = roster_sha256
            if args.responses_sha256 is not None:
                output["responses_sha256"] = args.responses_sha256
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    output.update(commitments=expected, declared_run_status=args.run_status)
    print(json.dumps(output, indent=2, sort_keys=True))
    return int(output["status"] != "completed")


if __name__ == "__main__":
    raise SystemExit(main())

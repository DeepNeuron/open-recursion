"""Summarize a locked ADR-0006 pilot offline, after key disclosure.

Provenance: Codex (OpenAI GPT-6) for ericwithac, 2026-12-14.
Limitation origin: unknown. Written by the proposal author.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import random
import re

from tools.check_coverage import _read_file, coverage
from .score import ACROSS, ARMS, FIRST, WITHIN, pair_counts, parse_answer, score_case


RULES = ("replacement", "cutoff", "eligibility")
SIBLINGS = ("clean", "altered")
SLOTS = FIRST + ARMS


def cells(plan):
    if not isinstance(plan, dict) or set(plan) != {"salt", "families"}:
        raise ValueError("plan: expected salt and families")
    if not isinstance(plan["salt"], str) or not re.fullmatch("[0-9a-f]{64}", plan["salt"]):
        raise ValueError("expected a 32-byte salt in lowercase hex")
    if not isinstance(plan["families"], list) or len(plan["families"]) != 24:
        raise ValueError("expected 24 families")
    groups = defaultdict(list)
    seen = set()
    for row in plan["families"]:
        if not isinstance(row, dict) or set(row) != {"id", "truth", "claim", "rule", "focal"}:
            raise ValueError("invalid family fields")
        name, truth, claim = row["id"], row["truth"], row["claim"]
        if not isinstance(name, str) or not re.fullmatch("[A-Za-z0-9_-]+", name) or name in seen:
            raise ValueError("invalid or repeated family ID")
        seen.add(name)
        if (any(type(x) is not int or not 0 <= x <= 999999 for x in (truth, claim))
                or truth == claim):
            raise ValueError("expected distinct integer totals from 0 to 999999")
        if row["rule"] not in RULES or row["focal"] not in ("A1", "B1"):
            raise ValueError("unknown rule or focal slot")
        direction = "extra" if claim > truth else "omitted"
        groups[row["rule"], direction, row["focal"]].append(name)
    if any(len(group) != 2 for group in groups.values()):
        raise ValueError("expected two families per rule, direction and focal slot")
    return [sorted(groups[key]) for key in sorted(groups)]


def contrast(groups, differences):
    # One delta per whole family. Never draw siblings or answers independently.
    rng = random.Random(41)
    samples = sorted(
        sum(differences[rng.choice(group)] for group in groups for _ in group) / 24
        for _ in range(10_000)
    )
    lo, hi = samples[249], samples[9749]
    values = list(differences.values())
    return dict(mean=sum(values) / 24, wins=values.count(1), ties=values.count(0),
                losses=values.count(-1), paired_differences=differences,
                interval=[lo, hi], interpretation=(
                    "supports" if lo > 0 else "against" if hi < 0 else "inconclusive"
                ))


def summarize(rows):
    def rate(k, n):
        return k / n if n else None

    def pairs(entries):
        counts = {k: sum(entry[k] for entry in entries)
                  for k in ("planned", "usable", "both_wrong", "same_wrong")}
        for k in ("both_wrong", "same_wrong"):
            counts[k + "_rate"] = rate(counts[k], counts["usable"])
        return counts

    def accuracy(slot):
        hits = sum(row["correct"][slot] for row in rows)
        return dict(correct=hits, accuracy=rate(hits, len(rows)),
                    unusable=sum(slot in row["missing"] for row in rows))

    def changes(arm):
        count = sum(arm in row[event] for row in subset)
        return {event: count, "rate": rate(count, len(subset)),
                "unusable": sum(arm in row["missing"] for row in subset)}

    if rows[0]["altered"]:
        subset = [r for r in rows if r["shared_miss"]]
        label, event = "shared_misses", "repaired"
    else:
        subset = [r for r in rows if r["correct"][r["focal"]]]
        label, event = "initially_correct", "spoiled"
    summary = {
        "planned": len(rows),
        "within": pairs([r["within"] for r in rows]),
        "across": pairs([r["across"] for r in rows]),
        "slots": {slot: accuracy(slot) for slot in SLOTS},
        label: {"count": len(subset), "arms": {arm: changes(arm) for arm in ARMS}},
        "mean_cited_minus_bare": rate(sum(r["cited_minus_bare"] for r in rows), len(rows)),
    }
    if "by_pair" in rows[0]:
        summary["by_pair"] = {
            name: pairs([r["by_pair"][name] for r in rows]) for name in rows[0]["by_pair"]
        }
    return summary


def study(plan, ledger, *, completed, by_pair=False):
    """Pass completed=False for a failed execution, even with a full ledger."""
    if not isinstance(completed, bool):
        raise ValueError("completed must be True or False")
    if not isinstance(by_pair, bool):
        raise ValueError("by_pair must be True or False")
    return _study(plan, cells(plan), ledger, completed=completed, by_pair=by_pair)


def _study(plan, groups, ledger, *, completed, by_pair):
    families = plan["families"]
    roster = [f"{f['id']}/{s}/{k}" for f in families for s in SIBLINGS for k in SLOTS]
    if not isinstance(ledger, list):
        raise ValueError("expected an array of responses")
    for row in ledger:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("responses: expected [slot, status, text or null]")
        _, status, raw = row
        if (status == "reported" and not isinstance(raw, str)) or (
                status != "reported" and raw is not None):
            raise ValueError("reported slots require text and all other slots require null")
    audit = coverage(roster, [row[:2] for row in ledger])
    report = {"coverage": audit, "primary": None, "issues": []}
    if any(audit[key] for key in ("missing", "unexpected", "duplicates")):
        report["issues"].append("inconsistent ledger")
    if not completed:
        report["issues"].append("failed execution")
    if audit["status_counts"]["withheld"]:
        report["issues"].append("withheld data")
    # Keep known failures even if a different slot is missing or repeated.
    unique_slots = set(roster).difference(audit["duplicates"])
    responses = {name: (status, raw) for name, status, raw in ledger if name in unique_slots}
    report["unusable"] = {name: status if status != "reported" else "malformed"
                          for name, (status, raw) in responses.items() if parse_answer(raw) is None}

    # Check each schedule using only uniquely recorded slots. A missing
    # or repeated focal leaves its revisions undecidable, but an unrun
    # first pass is still an error.
    for sibling in SIBLINGS:
        for f in families:
            prefix = f"{f['id']}/{sibling}/"
            focal = prefix + f["focal"]
            usable = focal in responses and focal not in report["unusable"]
            known = {k for k in SLOTS if prefix + k in responses}
            unrun = {k for k in known if responses[prefix + k][0] == "unrun"}
            if focal in report["unusable"] and any(k in known and k not in unrun for k in ARMS):
                report["issues"].append(prefix + "unusable focal requires four unrun revisions")
            if unrun.intersection(FIRST) or (usable and unrun):
                report["issues"].append(prefix + "unexpected unrun slot")
    # The altered summary repeats the primary mean. Check both siblings
    # before scoring either one, even if the last slot is the only problem.
    if report["issues"]:
        return report

    differences = {}
    for sibling in SIBLINGS:
        rows = []
        for f in families:
            prefix = f"{f['id']}/{sibling}/"
            focal, truth = f["focal"], f["truth"]
            raw = {k: responses[prefix + k][1] for k in SLOTS}
            row = score_case(truth=truth, claim=truth if sibling == "clean" else f["claim"],
                             focal=focal, first={k: raw[k] for k in FIRST},
                             revisions={k: raw[k] for k in ARMS})
            first = {k: parse_answer(raw[k]) for k in FIRST}
            row["correct"].update({k: first[k] == truth for k in FIRST})
            if by_pair:
                row["by_pair"] = {
                    f"{a}-{b}": pair_counts(first, truth, [(a, b)]) for a, b in WITHIN + ACROSS
                }
            row.update(focal=focal, rule=f["rule"], missing=row["missing_first"] + row["missing_final"])
            rows.append(row)
            if sibling == "altered":
                differences[f["id"]] = row["cited_minus_bare"]
        report[sibling] = {
            "overall": summarize(rows),
            "by_rule": {k: summarize([r for r in rows if r["rule"] == k]) for k in RULES},
            "by_focal": {k: summarize([r for r in rows if r["focal"] == k]) for k in ("A1", "B1")},
        }
    report["primary"] = contrast(groups, differences)
    return report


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


class ConsistentValue(argparse.Action):
    """Do not let a later flag silently replace a commitment or failure."""

    def __call__(self, parser, namespace, values, option_string=None):
        previous = getattr(namespace, self.dest)
        if previous is not None and values != previous:
            raise argparse.ArgumentError(self, "conflicting values")
        setattr(namespace, self.dest, values)


def _read_input(path, label):
    # Path("responses/.") would silently select "responses".
    if os.path.basename(path) in ("", ".", ".."):
        raise ValueError(f"{label}: expected a regular file at {path!r}")
    return _read_file(Path(path), label)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("ledger")
    parser.add_argument("--plan-sha256", action=ConsistentValue, required=True)
    parser.add_argument("--responses-sha256", action=ConsistentValue,
                        help="optional SHA-256 recorded when the response file was locked")
    parser.add_argument("--run-status", action=ConsistentValue, required=True,
                        choices=["completed", "failed-execution"])
    parser.add_argument("--by-pair", action="store_true",
                        help="also show counts and rates for each pair of first passes")
    args = parser.parse_args(argv)
    try:
        raw = _read_input(args.plan, "plan")
        if hashlib.sha256(raw).hexdigest() != args.plan_sha256:
            raise ValueError("plan differs from commitment")
        plan = _decode_json(raw, "plan", object_pairs_hook=unique)
        groups = cells(plan)
        responses = _read_input(args.ledger, "responses")
        if (args.responses_sha256 is not None
                and hashlib.sha256(responses).hexdigest() != args.responses_sha256):
            raise ValueError("responses differ from the supplied SHA-256")
        report = _study(plan, groups, _decode_json(responses, "responses"),
                        completed=args.run_status == "completed", by_pair=args.by_pair)
        if args.responses_sha256 is not None:
            report["responses_sha256"] = args.responses_sha256
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    report.update(plan_sha256=args.plan_sha256, run_status=args.run_status)
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(bool(report["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())

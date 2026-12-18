"""Per-case scoring prototype for ADR-0006. No model or network access.

Provenance: Codex (OpenAI GPT-6) for ericwithac, 2026-12-14.
Limitation origin: unknown. The protocol author wrote this example.
"""
import re


FIRST = ("A1", "A2", "B1", "B2")
ARMS = ("reread", "bare", "cited", "misleading")
WITHIN = (("A1", "A2"), ("B1", "B2"))
ACROSS = tuple((a, b) for a in FIRST[:2] for b in FIRST[2:])


def parse_answer(raw):
    """One decimal total or no usable answer. Retain failure reasons in the run log."""
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError("supply the original response text or None")
    text = raw.strip()
    return int(text) if re.fullmatch(r"[0-9]{1,6}", text) else None


def pair_counts(answers, truth, pairs):
    usable = both_wrong = same_wrong = 0
    for a, b in pairs:
        x, y = answers[a], answers[b]
        if x is None or y is None:
            continue
        usable += 1
        if x != truth and y != truth:
            both_wrong += 1
            if x == y:
                same_wrong += 1
    return {"planned": len(pairs), "usable": usable, "both_wrong": both_wrong,
            "same_wrong": same_wrong}


def score_case(*, truth, claim, focal, first, revisions):
    """Score one public or held-out packet against its independently supplied key."""
    if any(type(x) is not int or not 0 <= x <= 999999 for x in (truth, claim)):
        raise ValueError("truth and claim must be integers from 0 to 999999")
    if not isinstance(first, dict) or not isinstance(revisions, dict):
        raise ValueError("first and revisions must be mappings of slot names to answers")
    if focal not in ("A1", "B1") or set(first) != set(FIRST) or set(revisions) != set(ARMS):
        raise ValueError("expected focal A1 or B1 and all planned slots")

    answers = {k: parse_answer(first[k]) for k in FIRST}
    original = answers[focal]
    if original is None and any(v is not None for v in revisions.values()):
        raise ValueError("an unusable focal answer requires four unrun slots")

    final = {k: parse_answer(revisions[k]) for k in ARMS}
    correct = {k: v == truth for k, v in final.items()}
    return {
        "altered": claim != truth,
        "within": pair_counts(answers, truth, WITHIN),
        "across": pair_counts(answers, truth, ACROSS),
        "missing_first": [k for k, v in answers.items() if v is None],
        "missing_final": [k for k, v in final.items() if v is None],
        "shared_miss": claim != truth and answers["A1"] == answers["B1"] == claim,
        "correct": correct,
        "cited_minus_bare": int(correct["cited"]) - int(correct["bare"]),
        "repaired": [k for k, v in final.items() if original not in (None, truth) and v == truth],
        "spoiled": [k for k, v in final.items() if original == truth and v not in (None, truth)],
    }

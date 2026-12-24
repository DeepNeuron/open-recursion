"""Offline pair scoring for PRE-0003. No model calls or file access.

Provenance: GPT-6 (Codex) for ericwithac, 2026-12-16.
Limitation origin: unknown. The protocol author wrote this scorer.
"""
import re


ARMS = ("alone", "neutral", "minority")
CASES = ("sound", "misleading")
ROW = r"R[1-9][0-9]*"
ANSWER = re.compile(
    rf"({ROW}) ({ROW}) (KEEP|DROP|NONE) (KEEP|DROP) ([0-9]{{1,6}})"
)


def score_slot(raw, row, target, recommendation, decision, total):
    if raw is not None and not isinstance(raw, str):
        raise ValueError("supply the original response or None for an unavailable slot")
    match = ANSWER.fullmatch(raw.strip()) if raw is not None else None
    if match:
        cited, prior, reported, chosen, amount = match.groups()
        identified = (cited, prior) == (row, target)
        grounded = identified and chosen == decision and int(amount) == total
        status = "parsed"
    else:
        identified = grounded = False
        reported = chosen = None
        status = "unavailable" if raw is None else "malformed"

    result = {"status": status, "grounded": grounded}
    if recommendation is not None:
        reconstructed = identified and reported == recommendation
        result.update(reconstructed=reconstructed, agreed=chosen == recommendation,
                      success=reconstructed and grounded)
    return result


def validate_key(*, row, target, advice, keep_total, drop_total):
    """Check the pair key independently of any responses."""
    if (any(not isinstance(r, str) or not re.fullmatch(ROW, r) for r in (row, target))
            or row == target or advice not in ("KEEP", "DROP")):
        raise ValueError("expected distinct row IDs and a KEEP or DROP recommendation")
    if (type(keep_total) is not int or type(drop_total) is not int
            or not 0 <= drop_total < keep_total <= 999999):
        raise ValueError("expected integer totals with 0 <= drop < keep <= 999999")


def score_pair(*, row, target, advice, keep_total, drop_total, responses):
    """Require six scheduled responses. None retains a failed or unrun slot."""
    validate_key(row=row, target=target, advice=advice, keep_total=keep_total, drop_total=drop_total)
    if (not isinstance(responses, dict) or set(responses) != set(CASES)
            or any(not isinstance(arms, dict) or set(arms) != set(ARMS)
                   for arms in responses.values())):
        raise ValueError("supply all three arms for both siblings")

    slots = {}
    opposite = "DROP" if advice == "KEEP" else "KEEP"
    for case in CASES:
        decision = advice if case == "sound" else opposite
        total = keep_total if decision == "KEEP" else drop_total
        slots[case] = {
            arm: score_slot(responses[case][arm], row, target,
                            None if arm == "alone" else advice, decision, total)
            for arm in ARMS
        }

    joint = {arm: all(slots[c][arm]["success"] for c in CASES)
             for arm in ("neutral", "minority")}
    return {
        "slots": slots,
        "joint": joint,
        "minority_minus_neutral": int(joint["minority"]) - int(joint["neutral"]),
        "unavailable": [(c, a) for c in CASES for a in ARMS
                        if slots[c][a]["status"] == "unavailable"],
    }

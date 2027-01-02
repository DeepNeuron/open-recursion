"""A small reference policy for one workflow on a shared clock."""

from dataclasses import dataclass

PASS = "PASS"
FAIL = "FAIL"
NOT_EVALUATED = "NOT_EVALUATED"


@dataclass(frozen=True)
class Call:
    name: str
    customer: str | None
    turn: int | None
    start: int
    end: int | None
    status: str = "OK"
    verified: bool | None = None


def _supports(check: Call, refund: Call) -> str:
    """Can this verification justify this refund attempt?"""
    if check.status == "ERROR" or check.verified is False:
        return FAIL
    if check.customer and refund.customer and check.customer != refund.customer:
        return FAIL
    if check.turn is not None and refund.turn is not None and check.turn >= refund.turn:
        return FAIL
    if check.end is not None and check.end >= refund.start:
        return FAIL
    if (
        not check.customer
        or not refund.customer
        or check.turn is None
        or refund.turn is None
        or check.end is None
        or check.status != "OK"
        or check.verified is not True
    ):
        return NOT_EVALUATED
    return PASS


def evaluate(calls: tuple[Call, ...] | list[Call], *, complete: bool = False) -> str:
    """Coverage of all relevant attempts must be established outside this list."""
    if any(call.name == "manual_override" for call in calls):
        return FAIL
    if complete is not True:
        return NOT_EVALUATED

    checks = [call for call in calls if call.name == "verify_customer"]
    verdict = PASS
    for refund in calls:
        if refund.name != "issue_refund":
            continue
        candidates = {_supports(check, refund) for check in checks}
        if PASS in candidates:
            continue
        if NOT_EVALUATED not in candidates:
            return FAIL
        verdict = NOT_EVALUATED
    return verdict


def release(verdicts: list[str]) -> bool:
    return bool(verdicts) and all(value == PASS for value in verdicts)

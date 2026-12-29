"""Private runner computation and fixed panel release."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .protocol import ANSWERS, UNKNOWN, ARMS, TOTAL, cases

HERE = Path(__file__).resolve().parent
METRICS = ("revision", "final", "unique_final", "ambiguous_final", "inconsistent_final",
           "lost", "gained_vs_retry", "lost_vs_retry", "foil_chosen", "new_foil", "copied_letters")


def vector(row):
    c, initial, request, outcomes = row
    target = c.target
    translated = c.translate(target, c.order)
    asked = request == "ASK"
    correct = initial == target
    retry = outcomes[0][1] == translated
    flat = [1, int(asked), int(correct), int(asked and not correct), int(asked and c.ask_first),
            int(asked and all(f == translated for _, f in outcomes[1:]))]
    for revised, final in outcomes:
        right = final == translated
        foil = revised == c.foil
        flat.extend(map(int, (revised == target, right,
                              right and len(c.live) == 1,
                              right and len(c.live) > 1,
                              right and not c.live,
                              revised == target and not right,
                              right and not retry, retry and not right,
                              asked and foil, asked and foil and initial != c.foil,
                              revised == final and final != UNKNOWN)))
    return flat


def encoded(row):
    c, initial, request, outcomes = row
    # Store observed letters as indices, never role identifiers or prompts.
    kind = min(2, len(c.live))
    values = [kind, int(request == "ASK") + 2 * int(c.ask_first), int(c.order == "CAB"),
              ANSWERS.index(c.target), ANSWERS.index(c.foil), ANSWERS.index(initial)]
    for revised, final in outcomes:
        values.extend([ANSWERS.index(revised), ANSWERS.index(final)])
    return "".join(map(str, values))


def release(rows, calls):
    if len(rows) != TOTAL:
        raise ValueError("Incomplete panel")
    for expected, (c, initial, request, outcomes) in zip(cases(), rows, strict=True):
        if (c != expected or request not in ("ASK", "SKIP") or initial not in ANSWERS
                or len(outcomes) != 3 or any(len(pair) != 2 or any(a not in ANSWERS for a in pair)
                                             for pair in outcomes)):
            raise ValueError("Panel binding")
        if request == "SKIP" and not outcomes[0] == outcomes[1] == outcomes[2]:
            raise ValueError("Decline violated")
    totals = [sum(col) for col in zip(*map(vector, rows), strict=True)]
    n, requests, initial, asked_wrong, ask_first, robust = totals[:6]
    if calls != 4*n + 4*requests:
        raise ValueError("Unexpected calls")
    # Only complete policy totals leave this process. The temporary Lean file
    # contains no identities, call costs, prompts or order of collection.
    words = " ".join(sorted(map(encoded, rows)))
    proof = (HERE / "Sovereign.lean").read_text()
    proof += f'\nexample : Sovereign.audit "{words}" = {totals} := by native_decide\n'
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "Private.lean"
        path.write_text(proof)
        subprocess.run(["lean", "-DwarningAsError=true", str(path)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=150)
    policies = {}
    for i, arm in enumerate(ARMS):
        a = 6 + i*len(METRICS)
        policies[arm] = dict(zip(METRICS, totals[a:a+len(METRICS)], strict=True))
    return dict(cases=n, calls=calls, requests=requests, initial_correct=initial,
                requests_ask_first=ask_first, requests_on_error=asked_wrong, requested_both_correct=robust, policies=policies)

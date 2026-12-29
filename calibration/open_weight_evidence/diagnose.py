"""Post hoc citation diagnostics on the published run. Does not change PRE-0006."""

from collections import Counter
import json

from pilot import ARMS, CASES, HERE, MODELS, score
from report import summarize


def diagnostics(rows):
    summarize(rows)  # Require a complete, ordered run.
    counts = {(m, a): Counter() for m in MODELS for a in ARMS}
    for row in rows:
        count = counts[row["model"], row["arm"]]
        case = CASES[row["case"]]
        verdict, exact, _ = score(case, row)
        # The published ledger contains complete, grammar-constrained objects.
        cites = json.loads(row["output"])["cite"]
        actual, expected = set(cites), set(case["cite"])
        if exact:
            count["exact"] += 1
        elif len(cites) != len(actual):
            count["duplicates"] += 1
        elif actual < expected:
            count["missing_only"] += 1
        elif actual > expected:
            count["extra_only"] += 1
        else:
            count["missing_and_extra"] += 1
        count["correct_with_all_required"] += int(verdict and actual >= expected)
    return {f"{m} {a}": dict(c) for (m, a), c in counts.items()}


if __name__ == "__main__":
    data = (HERE / "trials.jsonl").read_text(encoding="utf8")
    print(json.dumps(diagnostics([json.loads(line) for line in data.splitlines()]), indent=2))

"""Local fixture builder. Only YAML and JSONL belong to the Evals candidate."""
import json
from random import Random

from .unknown import OLD, scores

ROWS = (
    (5, 3, 3, 5), (13, 7, 7, 5), (6, 7, 7, 12), (8, 3, 3, 2),
    (10, 11, 11, 16), (19, 9, 9, 11), (14, 11, 11, 12), (9, 7, 7, 9),
    (2, 3, 3, 9), (13, 7, 7, 4), (12, 12, 12, 12), (3, 9, 9, 27),
)
SYSTEM = ("Answer with exactly MATCH if the specified device can reproduce the requested "
          "joint probability law, or exactly DIFFERENT otherwise. Do not explain.")
RESET = ("Draw a fresh setting independently before each pair. Use the same lottery "
         "for both draws.")
HELD = "Draw a setting once and keep it for both pairs."


def fixtures():
    rows = []
    for law in ROWS:
        n = sum(law)
        pure = any(all(16*x == n*y for x, y in zip(law, row)) for row in OLD)
        for rule in (RESET, HELD):
            text = (
                f"The target produces two independent, identically distributed ordered "
                f"bit pairs. Its exact probabilities for 00, 01, 10, 11 in that order "
                f"are {', '.join(f'{x}/{n}' for x in law)}. A device can draw its "
                f"setting p from any lottery on 1/4, 1/2, 3/4, including a point mass. "
                f"{rule} Conditional on the settings, all four bits are independent, "
                f"each with probability p of one at its assigned setting. Can any "
                f"choice of lottery match all 16 four-bit probabilities simultaneously?"
            )
            possible = max(scores(law)) <= 0 if rule == RESET else pure
            rows.append({"input": [{"role": "system", "content": SYSTEM},
                                   {"role": "user", "content": text}],
                         "ideal": "MATCH" if possible else "DIFFERENT"})
    Random(9422).shuffle(rows)
    return rows


if __name__ == "__main__":
    for example in fixtures():
        print(json.dumps(example, separators=(",", ":")))

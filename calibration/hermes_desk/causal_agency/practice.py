"""Public controls for a future blind study. No holdout assignment is generated here."""
from itertools import product
from typing import NamedTuple

from .protocol import MASKS, joint, toggle


class View(NamedTuple):
    decision: int
    votes: tuple | None


def pair(anchor, query, responsive_side, show_votes):
    """Custodian projects the same fields for each side. Both receive the same edit."""
    if responsive_side not in ("L", "R") or type(show_votes) is not bool:
        raise ValueError("side or disclosure")
    if anchor not in MASKS or query not in MASKS:
        raise ValueError("six flags required")

    def view(v):
        return View(joint(v), v if show_votes else None)

    return tuple(view(query if side == responsive_side else anchor) for side in ("L", "R"))


def classify(before, after):
    """Evaluator sees only masked observations. Never guess when neither side moves."""
    a, b = before
    c, d = after
    if a != b or len({v.votes is None for v in (a, b, c, d)}) != 1:
        raise ValueError("unmatched observations")
    if c != a and d != b:
        raise ValueError("outside the one-frozen-pair model")
    return "L" if c != a else "R" if d != b else "abstain"


def demo():
    for show in (False, True):
        for edit in ("none", "one", "complement"):
            correct = abstain = error = 0
            for x, side in product(MASKS, ("L", "R")):
                queries = {"none": [x], "one": [toggle(x, i) for i in range(6)],
                           "complement": [tuple(1-b for b in x)]}
                for y in queries[edit]:
                    guess = classify(pair(x, x, side, show), pair(x, y, side, show))
                    correct += guess == side
                    abstain += guess == "abstain"
                    error += guess not in (side, "abstain")
            yield ("ballots" if show else "decision", edit, correct, abstain, error)


if __name__ == "__main__":
    print("view edit correct abstain wrong")
    for row in demo():
        print(*row)

"""Post hoc only. Permute the three recorded reviewer teams across fixed tape blocks."""
import json
from itertools import permutations

from .benchmark import HERE, NOTES, RULES, SEATS, check, render, schedule
from .forced import evaluate, matrix_plan
from ..p014.benchmark import decisions


def inspect():
    path = HERE / "matrix.jsonl"
    teams = evaluate()["selected"]
    answers = map(json.loads, path.read_text().splitlines())
    lookup = {(SEATS[i], t, note): check(a, i, t, note)
              for (i, t, note), a in zip(matrix_plan(), answers, strict=True)}
    accepted = [{k: all(lookup[team[t], t, note] is True for t in RULES) for k, note in NOTES.items()}
                for team in teams]
    counts = {}
    for order in permutations(range(3)):
        correct = 0
        for block, kind, case in schedule():
            if kind != "faults":
                continue
            feeds, roots = render(case, kind)
            mask = accepted[order[block]]
            votes = ["use" if mask[f.receipt] else "exclude" for f in feeds]
            action = decisions(feeds, votes, roots)["parallax"]
            correct += action == (sum(x >= 300 for x in case[2]) >= 3)
        counts["".join(str(i+1) for i in order)] = correct
    return dict(accepted=accepted, post_hoc_order_scores=counts)


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2))

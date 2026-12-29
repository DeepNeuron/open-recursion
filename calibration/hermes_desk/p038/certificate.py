"""Emit the actual ballots and Python totals as claims, checked by Lean."""
from . import benchmark as b, protocol as p


def emit():
    book, _ = b.replay(p.HERE / "calls.jsonl")
    print("import Translation\nopen Translate")
    for n in range(3):
        ballots = [[[p.LABELS.index(c) for c in book[s, i, n]] for s in p.SEATS]
                   for i in range(len(p.TASKS))]
        print(f"def arm{n} : List (List Key) := {ballots}")
    print("theorem noChange : arm0 = arm1 ∧ arm1 = arm2 ∧")
    print("    arm2.all (fun row => row == arm2[0]!) = true := by native_decide")
    totals = [b.summarize(book, n)["correct"] for n in range(3)]
    print("theorem primary : [arm0,arm1,arm2].all valid = true ∧")
    print(f"    [arm0,arm1,arm2].map Translate.count = {totals} := by native_decide")
    relation = ">" if b.score()["outcome"] == "supports" else "≤"
    print(f"theorem outcome : Translate.count arm2 {relation}")
    print("    max (Translate.count arm0) (Translate.count arm1) := by native_decide")


if __name__ == "__main__":
    emit()

"""Print a checkable witness for each surviving answer to A and Q."""
import argparse
import json

from .closure import NAMES, accurate, assumption, compatible, moment, signals, sources, verdict


def audit(reading, faults=1, shared=False):
    if type(faults) is not int or faults < 0 or any(type(x) is not int for x in reading):
        raise ValueError("expected integer counts and nonnegative fault budget")
    cell = compatible(reading, faults, shared)
    answers = {}
    for label, predicate in (("A", assumption), ("Q", accurate)):
        examples = {}
        for w in cell:
            value = "yes" if predicate(w) else "no"
            if value in examples:
                continue
            changes = [i for i, (a, b) in enumerate(zip(reading, signals(w))) if a != b]
            examples[value] = dict(hidden=w, moment=moment(w), total=2 + sum(w),
                                   mismatches=[NAMES[i] for i in changes],
                                   source_count=len({sources(shared)[i] for i in changes}))
        answers[label] = dict(verdict=verdict(cell, predicate), witnesses=examples)
    return dict(reading=reading, channels=NAMES[:len(reading)], shared=shared,
                faults=faults, compatible_worlds=len(cell), answers=answers)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reading", type=int, nargs="+", help="first 6, 7 or 10 of " + " ".join(NAMES))
    parser.add_argument("--faults", type=int, default=1)
    parser.add_argument("--shared", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.reading, args.faults, args.shared), indent=2))
    except ValueError as exc:
        parser.error(str(exc))

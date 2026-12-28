"""Compare both implementations without sourcing any expectation from the Lean output."""
from pathlib import Path
import sys

from .score import report


def expected(r):
    live = r["live"]
    for i, n in enumerate(live["qualified"]):
        yield f"qualified {3*i} {n}"
    for i, mode in enumerate(live["by_mode"]):
        yield f"passive {i} {mode['passive_correct']}"
        for key, flag in (("switch", "true"), ("stable", "false")):
            e = mode[key]
            stats = ("edges", "responses", "pivotal", "gains", "harms", "live_correct")
            yield " ".join(["edge", str(i), flag] + [str(e[k]) for k in stats])
    c = r["controls"]
    bins = [c["min_changed_flags"].get(str(i), 0) for i in range(7)]
    yield f"ideal {c['ideal']['switch']['changes']} {bins}"


if __name__ == "__main__":
    actual = Path(sys.argv[2]).read_text().splitlines()
    if actual != list(expected(report(sys.argv[1]))):
        raise SystemExit("Lean/Python disagreement")
    print("Lean and Python agree on both codebooks, pivotality and control distances.")

"""Compare ordered item identities, not just totals, between Python and Lean."""
from pathlib import Path
import sys

from . import protocol as p, score


def bits(indices):
    return sum(1 << i for i in indices)


def lines(data, summary):
    for s, name in enumerate(p.SEATS):
        g = summary["gates"][name]
        nums = [g[k] for k in ("hits", "perfect", "informative", "wins", "numerator", "denominator")]
        yield " ".join(map(str, ("gate", s, *nums, int(g["admitted"]))))
        if not g["admitted"]:
            continue
        role = summary["roles"][name]
        for k in ("extract", "use"):
            yield f"rules {s} {k} {role[k]}"
        rows = role["stages"]
        for stage, row in rows.items():
            yield f"step {s} {stage} {bits(score.hits(data, s, stage))} {bits(row['perfect'])}"
        for i in "123":
            x, y = [bits(rows[a+i]["continuous"]) for a in ("learn", "neutral")]
            yield f"alive {s} {i} {x} {y}"
        yield f"sets {s} {bits(role['demonstrated'])} {bits(role['witness'])}"


def compare(data, summary, output):
    expected = sorted(lines(data, summary))
    if sorted(output) != expected:
        raise ValueError("Lean replay disagrees with Python")
    print(f"Matched six gates and {len(summary['roles'])} admitted roles ({len(expected)} rows).")


if __name__ == "__main__":
    data, info = score.load(Path(sys.argv[1]))
    compare(data, score.score(data, info), Path(sys.argv[2]).read_text().splitlines())

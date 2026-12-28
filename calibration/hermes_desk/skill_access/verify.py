"""Compare the CSV-derived Lean transcripts with independently scored Python rows."""
from pathlib import Path
import sys

from . import protocol as p, score


def bits(indices):
    return sum(1<<i for i in indices)


def lines(summary):
    count = 0
    for s,name in enumerate(p.SEATS):
        g = summary["gates"][name]
        nums = [g[k] for k in ("hits","perfect","informative","wins","numerator","denominator")]
        yield " ".join(map(str, ("gate",s,*nums,int(g["admitted"]))))
        if not g["admitted"]:
            continue
        role = summary["roles"][name]
        yield f"sets {s} {bits(role['old'])} {bits(role['acquired'])} {bits(role['selected'])}"
        for j in role["tested"]:
            for arm in p.ARMS:
                yield f"mask {s} {j} {arm} {role['arms'][arm]['masks'][j]}"
            good = bits(i for i,k in enumerate(p.ARMS) if j in role["arms"][k]["rescued_joint"])
            yield f"rescue {s} {j} {int(j in role['eligible'])} {good}"
        count += len(role["arms"]["focus"]["rescued_joint"])
    yield f"witnesses {count}"


def compare(summary, output):
    expected = sorted(lines(summary))
    if expected != sorted(output):
        raise ValueError("different Lean and Python transcripts")
    total = sum(len(r["tested"]) for r in summary["roles"].values())
    print(f"Matched six gates, {total*9} masks and {total} recovery rows ({len(expected)} lines).")


if __name__ == "__main__":
    compare(score.score(*score.load(Path(sys.argv[1]))), Path(sys.argv[2]).read_text().splitlines())

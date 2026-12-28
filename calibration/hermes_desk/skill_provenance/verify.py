"""Compare every winner mask and fractional credit, not only final scores."""
import sys
from pathlib import Path

from . import protocol as p, score


def lines(data, r):
    t = score.traces(data)
    for a in p.STAGES:
        for src,s,j,h,wins,points in score.decode(t,a,"edges"):
            mask = sum(1<<k for k in wins)
            yield f"decode {a} {src} {s} {j} {h} {mask} {points}"
    for s,name in enumerate(p.SEATS):
        for stage in (*p.STAGES,"noise"):
            z = r["repeat_noise"][name] if stage=="noise" else r["roles"][name][stage]["order"]
            yield f"delta {s} {stage} {z['bits']} {z['changed']} {z['equal_hits_changed']}"
    yield r["verdict"]


def compare(data, report, output):
    expected = list(lines(data,report))
    if len(expected)!=3487 or sorted(output)!=sorted(expected):
        raise ValueError("different Lean and Python transcripts")
    print("Matched all 3456 edge predictions, 30 path/noise comparisons and the verdict.")


if __name__=="__main__":
    data,info = score.load(Path(sys.argv[1]))
    compare(data,score.score(data,info),Path(sys.argv[2]).read_text().splitlines())

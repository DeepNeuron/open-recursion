"""Compare every choice and matching decision with the standalone Lean calculation."""
from pathlib import Path
import sys

from . import protocol as p, score


def transcript(data):
    z,y,lengths=data
    report=score.score(z,y,lengths)
    for (s,k,g,h),ys in y.items():
        yield f"y {s} {k} {g} {h} "+''.join(map(str,ys))
    for b in score.BLOCKS:
        yield "m "+" ".join(map(str,(*b,*map(int,score.gate(y,b)))))
    for a,name in enumerate(score.SCHEDULES):
        for i,stage in enumerate(p.STAGES):
            row=report["tables"]["matched"][stage][name]
            yield f"c {a} {i} "+" ".join(str(row[x]) for x in ("old","foil","correct","both"))
    yield report["verdict"]


def compare(data,lines):
    expected=list(transcript(data))
    if len(expected)!=895 or sorted(expected)!=sorted(lines):
        raise ValueError("different Lean and Python transcripts")
    print("Matched 7200 decisions, 144 block gates, 30 matched count vectors and verdict",expected[-1])


if __name__=="__main__":
    compare(score.load(Path(sys.argv[1])),Path(sys.argv[2]).read_text().splitlines())

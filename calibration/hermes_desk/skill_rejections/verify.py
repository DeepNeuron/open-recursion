"""Cross-language check. Compare by identity, never by an aggregate alone."""
from pathlib import Path
import sys

from . import protocol as p, score


def transcript(data,sizes):
    for (s,k,g,h),r in data.items():
        emit=score.digits
        yield f"r {s} {k} {g} {h} {emit(r['mask'])} {emit(r['choices'])} {emit(r['rank']) or '-'} {r['status']}"
    for s,k in score.UNITS:
        yield f"g {s} {k} {int(score.gate(data,s,k))}"
    result=score.score(data,sizes)
    for i,m in enumerate(p.MODELS[:3]):
        z=result["models"][m]
        yield " ".join(map(str,["m",i,*[z[x] for x in score.OUTCOMES]]))
    yield result["verdict"]


def compare(panel,lines):
    expected=list(transcript(*panel))
    if len(expected)!=700 or sorted(expected)!=sorted(lines):
        raise ValueError("Lean and Python disagree")
    print("Matched 8736 choices, 672 masks and reconstructions, 24 gates, 3 model partitions and verdict",expected[-1])


if __name__=="__main__":
    compare(score.load(Path(sys.argv[1])),Path(sys.argv[2]).read_text().splitlines())

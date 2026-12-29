"""Cross-check whole path transcripts. Lean never reads the Python scores."""
from itertools import combinations
from pathlib import Path
import sys

from . import protocol as p, score


def lines(results):
    for split in combinations(range(4), 2):
        for gate in (score.GATES if split == p.VISIBLE else ("visible",)):
            for arm in p.ARMS:
                tables = {}
                for path in score.paths(results, arm, split, gate):
                    key = path.seat, path.world
                    if key not in tables:
                        states = score.table(results, *key, arm)
                        tables[key] = [sum(1 << i for i in state) for state in states]
                    hits = [tables[key][m] for m in path.masks]
                    yield f"{split[0]}{split[1]} {gate} {path.line(arm, hits)}"


def compare(results, output):
    expected = sorted(lines(results))
    if len(expected) != 8640 or len(set(expected)) != 8640:
        raise ValueError("wrong trajectory coverage")
    for py, lean in zip(expected, sorted(output), strict=True):
        if py != lean:
            raise ValueError(f"Python {py} disagrees with Lean {lean}")
    print("Lean and Python agree on 8640 trajectories including all 864 primary-arm paths.")


if __name__ == "__main__":
    compare(score.load(Path(sys.argv[1]))[0], Path(sys.argv[2]).read_text().splitlines())

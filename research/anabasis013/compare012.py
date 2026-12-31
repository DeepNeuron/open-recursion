"""Optional direct comparison against locally supplied 012 code."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import bench
import reader
import replay


def main(directory):
    path = directory / "simulator.py"
    if sha256(path.read_bytes()).hexdigest() != "698469309477d0cbe39337e7c1ea707f7f8af1916f5d15ecbe68f53f2500c8c6":
        raise ValueError("need pinned 012 simulator")
    old = runpy.run_path(str(path))
    unseen = Counter(bench.worlds())
    op = replay.frozen()["union"]
    for world in old["worlds"]():
        rows = [old["pulse"](world, i) for i in range(3)]
        masks = tuple(sum(1 << j for j in row | {i} if j < 3) for i, row in enumerate(rows))
        actual = sum(1 << i for i in old["truth"](world))
        unseen[masks, actual] -= 1
        archive = tuple(zip(masks, (int(3 in row) for row in rows), strict=True))

        def ask(q):
            return int(3 in old["pulse"](world, q.bit_length()-1, isolate=True))

        _, final = list(reader.revisit(3, op, archive, ask))[-1]
        if replay.decode(final) != {actual}:
            raise ValueError("012 attribution mismatch")
    if any(unseen.values()):
        raise ValueError("missing 012 worlds")
    print("012 matched all 200 archives and final attributions")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

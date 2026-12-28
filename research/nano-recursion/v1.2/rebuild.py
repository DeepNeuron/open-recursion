"""Optional replay from the reviewed PR 276 generator. No MLX or cache."""
import hashlib
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIN = "b0ffdaf5b7d288acad4c649de8187306693d0d92fad7555382881f0e7b721dda"


def replay(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("expected PR 276 sudoku_data.py at 596811d")
    gen = runpy.run_path(str(path))
    puzzles, solutions = gen["generate_base_puzzles"](500, 22, 28, seed=6202)
    bad = gen["make_hidden_contradiction_split"](puzzles, solutions, seed=7302)
    rows = []
    for i, (p, s, b, pos) in enumerate(zip(puzzles, solutions, bad["puzzles"],
                                           bad["corrupt_pos"], strict=True)):
        if p[pos] or not b[pos] or (p != b).sum() != 1:
            raise ValueError(f"unexpected corruption at {i}")
        rows.append(f"{i} {pos} {''.join(map(str, p))} {''.join(map(str, s))} {b[pos]}\n")
    return "".join(rows)


if __name__ == "__main__":
    generated = replay(Path(sys.argv[1])).encode()
    if generated != (ROOT / "sources.txt").read_bytes():
        raise SystemExit("source mismatch")
    print("500/500 source rows match")

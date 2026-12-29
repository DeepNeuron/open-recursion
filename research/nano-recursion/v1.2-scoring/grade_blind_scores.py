#!/usr/bin/env python3
"""Zero-dependency Python 3 offline verifier for Nano-Recursion v1.2 x PARALLAX blind scores.

Reads ../v1.2/pairs.txt and ../v1.2/strata.json directly (read-only) and independently verifies
every blind_scores_*.txt submission file:
  - Exactly 436 unique 81-digit boards matching all 218 solvable + 218 impossible twins bit-for-bit
  - Every score is finite (no NaN / Inf)
  - Computes exact pairwise wins, ties, losses, win rate (half-credit for ties), and Mann-Whitney AUROC
    across all 5 formal strata: all_218, review_212, singles_19, hall_7, and intersection_6.
"""
from __future__ import annotations

import json
import math
import pathlib


def auroc(neg: list[float], pos: list[float]) -> float:
    """Exact Mann-Whitney U AUROC (0.5 credit for ties, zero external deps)."""
    wins = 0.0
    for b in pos:
        for a in neg:
            if b > a:
                wins += 1.0
            elif b == a:
                wins += 0.5
    return wins / (len(neg) * len(pos))


def main() -> None:
    here = pathlib.Path(__file__).resolve().parent
    v12 = here.parent / "v1.2"
    pairs = []
    expected_boards = set()
    for line in (v12 / "pairs.txt").read_text().strip().splitlines():
        src, pos, sol, imp, wit = line.strip().split()
        pairs.append((int(src), int(pos), sol, imp, wit))
        expected_boards.add(sol)
        expected_boards.add(imp)
    assert len(pairs) == 218 and len(expected_boards) == 436

    strata_data = json.loads((v12 / "strata.json").read_text())
    by_src = {c["source"]: c for c in strata_data["cases"]}

    strata_idx = {
        "all_218": list(range(218)),
        "review_212": [i for i, p in enumerate(pairs) if by_src[p[0]]["review"][:2] == ["stall", "stall"]],
        "singles_19": [i for i, p in enumerate(pairs) if by_src[p[0]]["singles"][:2] == ["stall", "stall"]],
        "hall_7": [i for i, p in enumerate(pairs) if by_src[p[0]]["hall"][:2] == ["stall", "stall"]],
        "intersection_6": [i for i, p in enumerate(pairs) if by_src[p[0]]["hall"][:2] == ["stall", "stall"] and p[0] != 405],
    }
    assert [len(v) for v in strata_idx.values()] == [218, 212, 19, 7, 6]

    files = sorted(here.glob("blind_scores_*.txt"))
    assert files, "No blind_scores_*.txt files found"

    print(f"Verified {len(pairs)} pairs and {len(expected_boards)} unique boards against {v12}/pairs.txt\n")
    print(f"{'Submission':<32s} | {'All 218 (W/T/L, AU)':<22s} | {'Singles 19 (W, AU)':<19s} | {'Hall 7':<8s} | {'Inter 6'}")
    print("-" * 100)

    for fp in files:
        scores: dict[str, float] = {}
        raw_lines = fp.read_text().strip().splitlines()
        assert len(raw_lines) == 436, f"{fp.name}: expected 436 lines, got {len(raw_lines)}"
        for line in raw_lines:
            board, val_s = line.strip().split()
            val = float(val_s)
            assert math.isfinite(val), f"{fp.name}: non-finite score {val_s}"
            assert len(board) == 81 and board.isdigit(), f"{fp.name}: malformed board"
            assert board not in scores, f"{fp.name}: duplicate board"
            scores[board] = val
        assert set(scores.keys()) == expected_boards, f"{fp.name}: board set mismatch vs pairs.txt"

        row_stats = {}
        for sname, idxs in strata_idx.items():
            sol_s = [scores[pairs[i][2]] for i in idxs]
            imp_s = [scores[pairs[i][3]] for i in idxs]
            w = sum(1 for a, b in zip(sol_s, imp_s) if b > a)
            t = sum(1 for a, b in zip(sol_s, imp_s) if b == a)
            l = sum(1 for a, b in zip(sol_s, imp_s) if b < a)
            au = auroc(sol_s, imp_s)
            row_stats[sname] = (w, t, l, (w + 0.5 * t) / len(idxs), au)

        a = row_stats["all_218"]
        s19 = row_stats["singles_19"]
        h7 = row_stats["hall_7"]
        i6 = row_stats["intersection_6"]
        print(
            f"{fp.name:<32s} | {a[0]:3d}/{a[1]}/{a[2]:2d} ({a[3]*100:5.1f}%, {a[4]:.3f}) | "
            f"{s19[0]:2d}/19 ({s19[3]*100:5.1f}%, {s19[4]:.3f}) | "
            f"{h7[0]}/7      | {i6[0]}/6"
        )

    print("\nALL BLIND SCORE FILES PASSED EXACT BOARD-SET AND FINITE-SCORE AUDIT.")


if __name__ == "__main__":
    main()

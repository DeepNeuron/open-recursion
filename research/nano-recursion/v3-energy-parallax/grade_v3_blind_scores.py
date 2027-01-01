#!/usr/bin/env python3
"""Zero-dependency Python 3 offline verifier for Nano-Recursion v3 (H-8604 / PRE-8604 / RES-8604).

Reads ../v1.2/pairs.txt and ../v1.2/strata.json directly (read-only) and independently verifies
every blind_scores_*.txt file in this directory:
  - Exactly 436 unique 81-digit boards matching all 218 solvable + 218 impossible twins bit-for-bit.
  - Every score is finite (no NaN / Inf).
  - Exact pairwise wins, ties, losses, win rate (half-credit for ties), and Mann-Whitney U AUROC
    across all 5 formal strata: all_218, review_212, singles_19, hall_7, and intersection_6.
  - Cross-checks every number against v3_summary.json within 1e-4.
"""
from __future__ import annotations

import json
import math
import pathlib


def auroc(neg: list[float], pos: list[float]) -> float:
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

    strata_cases = {c["source"]: c for c in json.loads((v12 / "strata.json").read_text())["cases"]}
    masks = {
        "all_218": list(range(218)),
        "review_212": [i for i, p in enumerate(pairs) if strata_cases[p[0]]["review"][:2] == ["stall", "stall"]],
        "singles_19": [i for i, p in enumerate(pairs) if strata_cases[p[0]]["singles"][:2] == ["stall", "stall"]],
        "hall_7": [i for i, p in enumerate(pairs) if strata_cases[p[0]]["hall"][:2] == ["stall", "stall"]],
        "intersection_6": [i for i, p in enumerate(pairs) if strata_cases[p[0]]["hall"][:2] == ["stall", "stall"] and p[0] != 405],
    }
    assert {k: len(v) for k, v in masks.items()} == {
        "all_218": 218,
        "review_212": 212,
        "singles_19": 19,
        "hall_7": 7,
        "intersection_6": 6,
    }

    summary = json.loads((here / "v3_summary.json").read_text())
    files = sorted(here.glob("blind_scores_*.txt"))
    assert len(files) == 6, f"Expected 6 blind score files, found {len(files)}"

    print(f"{'Submission File':<38s} | {'All 218 (Win / AU)':<18s} | {'Rev 212':<15s} | {'Sng 19 (Win / AU)':<18s} | {'H7':<4s} | {'I6'}")
    print("-" * 108)

    for fp in files:
        tag = fp.stem.replace("blind_scores_", "")
        lines = fp.read_text().strip().splitlines()
        assert len(lines) == 436, f"{fp.name}: expected 436 rows, got {len(lines)}"
        scores: dict[str, float] = {}
        for line in lines:
            board, sval = line.strip().split()
            val = float(sval)
            assert math.isfinite(val), f"{fp.name}: non-finite score {sval}"
            assert board not in scores, f"{fp.name}: duplicate board"
            scores[board] = val
        assert set(scores.keys()) == expected_boards, f"{fp.name}: board set mismatch"

        row_res = {}
        for sname, idxs in masks.items():
            sol_sc = [scores[pairs[i][2]] for i in idxs]
            imp_sc = [scores[pairs[i][3]] for i in idxs]
            wins = sum(1 for a, b in zip(sol_sc, imp_sc) if b > a)
            ties = sum(1 for a, b in zip(sol_sc, imp_sc) if b == a)
            n = len(idxs)
            wr = (wins + 0.5 * ties) / n
            au = auroc(sol_sc, imp_sc)
            row_res[sname] = {"wins": wins, "ties": ties, "win_rate": round(wr, 4), "auroc": round(au, 4)}

        # Cross-check against v3_summary.json
        expected = summary["blind_v1_2_methods"][tag]
        for sname in masks:
            assert abs(row_res[sname]["win_rate"] - expected[sname]["win_rate"]) <= 1e-4, (tag, sname, row_res[sname], expected[sname])
            assert abs(row_res[sname]["auroc"] - expected[sname]["auroc"]) <= 1e-4, (tag, sname, row_res[sname], expected[sname])

        r_all = row_res["all_218"]
        r_rev = row_res["review_212"]
        r_s19 = row_res["singles_19"]
        print(
            f"{fp.name:<38s} | {r_all['win_rate']*100:5.1f}% ({r_all['auroc']:.4f})   | "
            f"{r_rev['win_rate']*100:5.1f}% ({r_rev['auroc']:.4f}) | "
            f"{r_s19['win_rate']*100:5.1f}% ({r_s19['auroc']:.4f})   | "
            f"{row_res['hall_7']['wins']}/7  | {row_res['intersection_6']['wins']}/6"
        )

    print("\nALL 6 BLIND SCORE FILES PASSED EXACT BOARD-SET, FINITENESS, AND SUMMARY-AGREEMENT CHECKS.")


if __name__ == "__main__":
    main()

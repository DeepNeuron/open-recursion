#!/usr/bin/env python3
"""Blind Shuffled Scorer for DeepNeuron/open-recursion `research/nano-recursion/v1.2/` (H-4218 / PRE-4218).

Strictly follows the blind scoring protocol in `research/nano-recursion/v1.2/README.md`:
  - Extracts all 436 unique boards (218 solvable + 218 impossible) from `pairs.txt`.
  - Shuffles row order deterministically with ZERO labels, IDs, pivot positions, or witnesses.
  - Scores each board strictly in isolation using a fixed domain-agnostic uncertainty function
    (ZERO Sudoku rules, ZERO constraint checks, ZERO retraining!).
  - Emits exact `<81-digit-board> <finite-score>` output files (higher = more uncertain)
    and evaluates pairwise win rate + AUROC across EVERY formal stratum in `strata.json`:
      * all_218
      * review_stall_stall (212)
      * singles_stall_stall (19 — naked + hidden singles both stall!)
      * hall_stall_stall (7 — IDs 44, 52, 136, 221, 405, 411, 473!)
      * intersection_stall_stall (6 — excluding 405!)
"""
from __future__ import annotations

import datetime
import json
import pathlib
import time

import mlx.core as mx
import numpy as np

from eval_parallax_both_stalled_probes import forward_with_latents
from maze_data import compute_auroc
from run_pre_nano_009_arloop_v2 import LoopedNanoGPTv2, LoopedV2Config
from run_pre_nano_018_neural_mrv_tree import tree_of_loops
from sudoku_recursion import FlatSudokuNanoGPT, LoopedSudokuNanoGPT, SudokuFlatConfig, SudokuLoopedConfig


def parse_pairs(pairs_path: pathlib.Path) -> list[dict]:
    rows = []
    for line in pairs_path.read_text().strip().splitlines():
        src_id, pos, sol_s, imp_s, wit_s = line.strip().split()
        rows.append(
            {
                "source": int(src_id),
                "pos": int(pos),
                "sol_str": sol_s,
                "imp_str": imp_s,
                "wit_str": wit_s,
                "sol_arr": np.array([int(c) for c in sol_s], dtype=np.int32),
                "imp_arr": np.array([int(c) for c in imp_s], dtype=np.int32),
                "wit_arr": np.array([int(c) for c in wit_s], dtype=np.int32),
            }
        )
    return rows


def score_blind_single_pass(model, boards: np.ndarray, arch: str, n_loops: int = 48) -> tuple[np.ndarray, np.ndarray]:
    """Score shuffled boards strictly in isolation; return (uncertainty_score, pred_digits)."""
    scores, preds = [], []
    for s in range(0, len(boards), 64):
        xb = mx.array(boards[s : s + 64])
        if arch == "v2":
            pr, ent, mc, _ = forward_with_latents(model, xb, n_loops=n_loops)
            sc = ent + 0.35 * mc
            pd = mx.argmax(pr, axis=-1) + 1
        else:
            lg = model(xb) if arch == "flat" else model(xb, n_loops=n_loops)
            pr = mx.softmax(lg, axis=-1)
            pc = mx.clip(pr, 1e-6, 1.0)
            ent = -mx.mean(mx.sum(pc * mx.log(pc), axis=-1), axis=-1)
            mc = 1.0 - mx.min(mx.max(pr, axis=-1), axis=-1)
            sc = ent + 0.35 * mc
            pd = mx.argmax(pr, axis=-1) + 1
        mx.eval(sc, pd)
        scores.append(np.asarray(sc, dtype=np.float32))
        preds.append(np.asarray(pd, dtype=np.int32))
    return np.concatenate(scores), np.concatenate(preds)


def main() -> None:
    t0 = time.perf_counter()
    base = pathlib.Path("runs/upstream_v1_2")
    pairs = parse_pairs(base / "pairs.txt")
    strata = json.loads((base / "strata.json").read_text())
    cases_by_src = {c["source"]: c for c in strata["cases"]}
    assert len(pairs) == 218

    # Build strict blind shuffled pool of 436 unique 81-digit boards (zero labels/IDs!)
    board_strs = []
    for p in pairs:
        board_strs.append(p["sol_str"])
        board_strs.append(p["imp_str"])
    assert len(set(board_strs)) == 436, "All 436 twin boards must be unique"
    rng = np.random.default_rng(4218)
    perm = rng.permutation(436)
    shuf_strs = [board_strs[i] for i in perm]
    shuf_boards = np.array([[int(c) for c in s] for s in shuf_strs], dtype=np.int32)

    # Stratum index masks over the 218 pairs
    idx_all = np.arange(218)
    idx_rev = np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["review"][:2] == ["stall", "stall"]])
    idx_sng = np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["singles"][:2] == ["stall", "stall"]])
    idx_hal = np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["hall"][:2] == ["stall", "stall"]])
    idx_int = np.array([i for i in idx_hal if pairs[i]["source"] != 405])
    assert (len(idx_rev), len(idx_sng), len(idx_hal), len(idx_int)) == (212, 19, 7, 6), (
        len(idx_rev), len(idx_sng), len(idx_hal), len(idx_int)
    )
    strata_masks = {
        "all_218": idx_all,
        "review_212": idx_rev,
        "singles_19": idx_sng,
        "hall_7": idx_hal,
        "intersection_6": idx_int,
    }

    # Load frozen models
    m_flat = FlatSudokuNanoGPT(SudokuFlatConfig())
    m_flat.load_weights("runs/pre_nano_005_sudoku_flat.safetensors")

    m_v1 = LoopedSudokuNanoGPT(SudokuLoopedConfig())
    m_v1.load_weights("runs/pre_nano_005_sudoku_looped.safetensors")

    m_v2 = LoopedNanoGPTv2(LoopedV2Config(vocab_size=10, out_dim=9, grid_size=9, use_dwconv=False, domain="sudoku"))
    m_v2.load_weights("runs/pre_nano_009_sudoku_arloop_v2.safetensors")

    m_v2s = LoopedNanoGPTv2(LoopedV2Config(vocab_size=10, out_dim=9, grid_size=9, use_dwconv=False, domain="sudoku"))
    m_v2s.load_weights("runs/pre_nano_009_sudoku_arloop_v2.safetensors")
    pw = np.asarray(m_v2s.core[0].proj.weight).copy()
    pw[:, 7 * 32 : 8 * 32] *= 1.3
    m_v2s.core[0].proj.weight = mx.array(pw)
    mx.eval(m_flat.parameters(), m_v1.parameters(), m_v2.parameters(), m_v2s.parameters())

    # Score all 436 shuffled boards blindly in isolation for each method
    methods: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    methods["flat_21.2M_K1"] = score_blind_single_pass(m_flat, shuf_boards, "flat", n_loops=1)
    methods["v1_2.50M_K48"] = score_blind_single_pass(m_v1, shuf_boards, "v1", n_loops=48)
    methods["v2_2.72M_K48"] = score_blind_single_pass(m_v2, shuf_boards, "v2", n_loops=48)
    methods["v2s_2.72M_K48"] = score_blind_single_pass(m_v2s, shuf_boards, "v2", n_loops=48)

    # Neural-MRV Depth-1/2/3 Tree-of-Loops on the EXACT 436 blind shuffled boards!
    tree_res = tree_of_loops(m_v2s, shuf_boards, max_depth=3, mode="neural_mrv")
    for d in (1, 2, 3):
        methods[f"v2s_tree_D{d}"] = (tree_res[d]["min_u"], tree_res[d]["best_pred"])

    # Write the exact blind submission format for ALL 7 evaluated methods so any reviewer can re-grade every row offline!
    for tag, (sc_arr, _) in methods.items():
        lines = [f"{shuf_strs[i]} {float(sc_arr[i]):.8f}" for i in range(436)]
        (base / f"blind_scores_{tag}.txt").write_text("\n".join(lines) + "\n")

    # Unshuffle by board string lookup ONLY during grading (proves row-order invariance!)
    report = {"timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "methods": {}}
    print(f"{'Method':<18s} | {'All 218 (Sol/Win/AU)':<23s} | {'Singles 19 (Sol/Win/AU)':<24s} | {'Hall 7 (Sol/Win)':<18s} | {'Inter 6 (Sol/Win)'}")
    print("-" * 110)

    for mname, (sc_shuf, pd_shuf) in methods.items():
        score_map = {shuf_strs[i]: float(sc_shuf[i]) for i in range(436)}
        pred_map = {shuf_strs[i]: pd_shuf[i] for i in range(436)}

        s_sc = np.array([score_map[p["sol_str"]] for p in pairs], dtype=np.float32)
        i_sc = np.array([score_map[p["imp_str"]] for p in pairs], dtype=np.float32)
        solved = np.array([bool(np.array_equal(pred_map[p["sol_str"]], p["wit_arr"])) for p in pairs])

        mrec = {"strata": {}, "hall7_per_source": {}}
        for sname, idxs in strata_masks.items():
            a, b = s_sc[idxs], i_sc[idxs]
            wins = int((b > a).sum())
            ties = int((b == a).sum())
            losses = int((b < a).sum())
            n = len(idxs)
            lbl = np.concatenate([np.zeros(n), np.ones(n)])
            au = float(compute_auroc(np.concatenate([a, b]), lbl))
            mrec["strata"][sname] = {
                "n": n,
                "solved": int(solved[idxs].sum()),
                "solve_rate": round(float(solved[idxs].mean()), 4),
                "wins": wins,
                "ties": ties,
                "losses": losses,
                "win_rate_half_ties": round((wins + 0.5 * ties) / n, 4),
                "auroc": round(au, 4),
            }
        for i in idx_hal:
            src = pairs[i]["source"]
            mrec["hall7_per_source"][str(src)] = {
                "solved": bool(solved[i]),
                "sol_u": round(float(s_sc[i]), 5),
                "imp_u": round(float(i_sc[i]), 5),
                "imp_gt_sol": bool(i_sc[i] > s_sc[i]),
            }
        report["methods"][mname] = mrec
        s_all = mrec["strata"]["all_218"]
        s_19 = mrec["strata"]["singles_19"]
        s_7 = mrec["strata"]["hall_7"]
        s_6 = mrec["strata"]["intersection_6"]
        print(
            f"{mname:<18s} | {s_all['solved']:3d}/218 {s_all['win_rate_half_ties']*100:5.1f}% ({s_all['auroc']:.3f}) | "
            f"{s_19['solved']:2d}/19  {s_19['win_rate_half_ties']*100:5.1f}% ({s_19['auroc']:.3f})  | "
            f"{s_7['solved']}/7  {s_7['wins']}/7 ({s_7['win_rate_half_ties']*100:5.1f}%) | "
            f"{s_6['solved']}/6  {s_6['wins']}/6 ({s_6['win_rate_half_ties']*100:5.1f}%)"
        )

    out_p = base / "blind_v1_2_grading_summary.json"
    out_p.write_text(json.dumps(report, indent=2))
    print(f"\nElapsed: {time.perf_counter()-t0:.2f}s | Saved {out_p}")
    print("\n=== HALL 7 DETAIL (v2s_tree_D2 vs v2s_tree_D3) ===")
    for src in (44, 52, 136, 221, 405, 411, 473):
        d2 = report["methods"]["v2s_tree_D2"]["hall7_per_source"][str(src)]
        d3 = report["methods"]["v2s_tree_D3"]["hall7_per_source"][str(src)]
        print(f"  source {src:3d} | D2: solved={str(d2['solved']):5s} sol_u={d2['sol_u']:.4f} imp_u={d2['imp_u']:.4f} win={d2['imp_gt_sol']} | D3: solved={str(d3['solved']):5s} sol_u={d3['sol_u']:.4f} imp_u={d3['imp_u']:.4f} win={d3['imp_gt_sol']}")


if __name__ == "__main__":
    main()

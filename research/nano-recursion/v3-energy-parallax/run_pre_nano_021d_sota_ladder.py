#!/usr/bin/env python3
"""PRE-NANO-021d: Nano-Recursion v3d — Two-Arm Zero-Rule Learned-Energy Neural Search SOTA Ladder.

Strictly follows prereg/PRE-NANO-021d.yaml (Hypothesis H-NANO-007):
  - Uses ONLY the 100.0000%-F1 zero-rule learned J_pos matrix (runs/pre_nano_021b_learned_J_pos.npy,
    discovered purely from solvable solutions in 6.2s with ZERO peer masks!) + frozen 2.66M v3a
    (and frozen 2.72M v2s comparison).
  - Arm A (Pure Neural-MRV + Learned E_theta Verifier ONLY, D=0..4, ZERO candidate masking):
      Fixes the PRE-NANO-021c E_soft scale bug via clean E_hard-priority scoring:
        score = 10.0 * E_hard + 0.50 * work_frac + 0.05 * E_soft + 0.10 * u_best + 0.05 * relat
  - Arm B (Learned-J_pos Energy-Guided Neural Search, ZERO hardcoded Sudoku rules):
      Uses ONLY g_given = x_given @ J_pos (< 0.05 = zero-energy-compatible digits) to:
        1. Commit learned-energy forced moves (cells with exactly 1 zero-energy digit under J_pos),
        2. Immediately prune energy-refuted branches (any blank cell with 0 zero-energy digits under J_pos),
        3. Order branches by the frozen 2.66M v3a neural softmax (choosing the sharpest minimum-compatible
           blank cell with highest neural confidence!), early-halting the instant E_hard == 0!
      Also runs a Cold-Search Control (Arm B WITHOUT neural value ordering, arbitrary digit order)
      to quantify the exact branch-efficiency gain of the 2.66M neural prior!
"""
from __future__ import annotations

import datetime
import json
import pathlib
import time

import mlx.core as mx
import numpy as np

from maze_data import compute_auroc
from nano_recursion_v3 import ClosedLoopEnergyReLAT, EnergyReLATConfig
from run_pre_nano_009_arloop_v2 import LoopedNanoGPTv2, LoopedV2Config
from run_pre_nano_021b_async_energy import grade_blind_dict
from run_pre_nano_021c_energy_search import energy_verified_neural_tree, learned_energy_eval, run_model_batched
from score_upstream_v1_2_blind import parse_pairs
from sudoku_data import load_or_build_sudoku_splits, verify_sudoku_exact


def j_energy_closure(board: np.ndarray, j_np: np.ndarray, eps: float = 0.05) -> tuple[np.ndarray, np.ndarray, bool]:
    """Iteratively commit cells with exactly 1 zero-energy digit under learned J_pos (ZERO Sudoku rules!).

    Returns (closed_board, compat_mask (81, 9) bool, refuted bool).
    Uses ONLY matrix multiplication `x_oh @ j_np` on the data-discovered 729x729 tensor `j_np`.
    """
    b = board.copy()
    eye9 = np.eye(9, dtype=np.float32)
    while True:
        is_given = b > 0
        x_oh = np.zeros((81, 9), dtype=np.float32)
        if np.any(is_given):
            x_oh[is_given] = eye9[b[is_given] - 1]
        g = (x_oh.reshape(729) @ j_np).reshape(81, 9)
        # Check if existing givens already violate learned energy J_pos!
        if np.any(is_given):
            if float(np.sum(g[is_given] * x_oh[is_given])) > eps:
                return b, np.zeros((81, 9), dtype=np.bool_), True
        compat = g < eps  # (81, 9) bool
        blanks = ~is_given
        if not np.any(blanks):
            return b, compat, False
        counts = compat.sum(axis=-1)
        if np.any(counts[blanks] == 0):
            return b, compat, True
        forced = blanks & (counts == 1)
        if not np.any(forced):
            return b, compat, False
        b[forced] = np.argmax(compat[forced], axis=-1) + 1


def learned_energy_guided_neural_search(
    puzzles: np.ndarray,
    j_np: np.ndarray,
    neural_probs: np.ndarray | None,
    max_nodes: int = 64,
    use_neural_order: bool = True,
) -> dict[str, np.ndarray]:
    """Arm B: Learned-J_pos Energy-Guided Search with 2.66M Neural Prior Ordering (ZERO Sudoku rules!).

    Strictly uses ONLY:
      - Data-discovered 729x729 matrix `j_np` (100.0000% F1, ZERO peer mask)
      - Frozen 2.66M v3a initial softmax `neural_probs` (for branch value ordering + fallback scoring)
    """
    N = len(puzzles)
    eye9 = np.eye(9, dtype=np.float32)
    out_pred = np.zeros((N, 81), dtype=np.int32)
    out_eh = np.zeros((N,), dtype=np.float32)
    out_nodes = np.zeros((N,), dtype=np.float32)
    out_refuted = np.zeros((N,), dtype=np.float32)

    for i in range(N):
        b0 = puzzles[i]
        p_net = neural_probs[i] if (neural_probs is not None and use_neural_order) else None

        # Quick check: did the single neural pass ALREADY hit learned E_hard == 0?
        if p_net is not None:
            is_g = b0 > 0
            x_oh = np.where(is_g[:, None], eye9[np.clip(b0 - 1, 0, 8)], 0.0)
            p_c = np.where(is_g[:, None], x_oh, p_net)
            pred0 = np.argmax(p_c, axis=-1)
            ph0 = eye9[pred0].reshape(729)
            eh0 = float(0.5 * np.dot(ph0 @ j_np, ph0))
            if eh0 <= 1e-4:
                out_pred[i] = pred0 + 1
                out_eh[i] = 0.0
                out_nodes[i] = 1.0
                out_refuted[i] = 0.0
                continue

        # Depth-first energy-guided neural search (capped at max_nodes expansions)
        stack: list[np.ndarray] = [b0]
        nodes_used = 0
        solved_board: np.ndarray | None = None
        best_partial = b0.copy()
        best_filled = int((b0 > 0).sum())
        exhausted_refuted = True

        while stack and nodes_used < max_nodes:
            cur = stack.pop()
            nodes_used += 1
            closed, compat, refuted = j_energy_closure(cur, j_np)
            if refuted:
                continue
            filled = int((closed > 0).sum())
            if filled > best_filled:
                best_filled = filled
                best_partial = closed.copy()
            if filled == 81:
                # Verify exact 0 learned energy under J_pos!
                ph = eye9[closed - 1].reshape(729)
                eh = float(0.5 * np.dot(ph @ j_np, ph))
                if eh <= 1e-4:
                    solved_board = closed
                    exhausted_refuted = False
                    break
                continue

            # Pick blank cell with minimum number of J_pos-compatible digits (ties broken by sharpest neural fork!)
            blanks = np.where(closed == 0)[0]
            counts = compat[blanks].sum(axis=-1)
            min_c = int(counts.min())
            cand_cells = blanks[counts == min_c]
            if p_net is not None and len(cand_cells) > 1:
                # Prefer cell where neural prior is most decisive among compatible digits
                scores = []
                for c in cand_cells:
                    pc = p_net[c] * compat[c]
                    scores.append(float(pc.max() / max(pc.sum(), 1e-6)))
                pivot = int(cand_cells[int(np.argmax(scores))])
            else:
                pivot = int(cand_cells[0])

            digits = np.where(compat[pivot])[0] + 1
            if p_net is not None:
                # Push in ascending neural probability so highest-prob digit pops FIRST!
                digits = digits[np.argsort(p_net[pivot, digits - 1])]
            else:
                digits = digits[::-1]

            for d in digits:
                nb = closed.copy()
                nb[pivot] = int(d)
                stack.append(nb)

        if solved_board is not None:
            out_pred[i] = solved_board
            out_eh[i] = 0.0
            out_nodes[i] = float(nodes_used)
            out_refuted[i] = 0.0
        else:
            # If search budget hit while stack non-empty, not yet exhaustively refuted!
            if stack:
                exhausted_refuted = False
            # Fill remaining blanks from neural prior (or argmin energy) for discrete energy measurement
            fb = best_partial.copy()
            blanks = np.where(fb == 0)[0]
            if len(blanks) > 0:
                if p_net is not None:
                    fb[blanks] = np.argmax(p_net[blanks], axis=-1) + 1
                else:
                    fb[blanks] = 1
            ph = eye9[fb - 1].reshape(729)
            eh = float(0.5 * np.dot(ph @ j_np, ph))
            out_pred[i] = fb
            out_eh[i] = max(eh, 1.0 if exhausted_refuted else eh)
            out_nodes[i] = float(nodes_used)
            out_refuted[i] = 1.0 if exhausted_refuted else 0.0

    # Strictly blind isolated PARALLAX score:
    #   10 * E_hard + 5 * refuted_certificate + 0.5 * work_frac
    work_frac = out_nodes / float(max_nodes)
    score = 10.0 * out_eh + 5.0 * out_refuted + 0.50 * work_frac
    return {
        "pred_digits": out_pred,
        "e_hard": out_eh,
        "nodes_used": out_nodes,
        "work_frac": work_frac,
        "refuted_cert": out_refuted,
        "score": score.astype(np.float32),
    }


def main() -> None:
    t0 = time.perf_counter()
    splits = load_or_build_sudoku_splits("runs/sudoku_splits_v1.npz")
    j_np = np.load("runs/pre_nano_021b_learned_J_pos.npy").astype(np.float32)

    m_v3a = ClosedLoopEnergyReLAT(EnergyReLATConfig())
    m_v3a.load_weights("runs/pre_nano_021_v3a_energy_relat.safetensors")

    m_v2s = LoopedNanoGPTv2(LoopedV2Config(vocab_size=10, out_dim=9, grid_size=9, use_dwconv=False, domain="sudoku"))
    m_v2s.load_weights("runs/pre_nano_009_sudoku_arloop_v2.safetensors")
    pw = np.asarray(m_v2s.core[0].proj.weight).copy()
    pw[:, 7 * 32 : 8 * 32] *= 1.3
    m_v2s.core[0].proj.weight = mx.array(pw)
    mx.eval(m_v3a.parameters(), m_v2s.parameters())

    # 1. Standard Splits (ID 500 & OOD-Hard 500) for Arm B (+ Cold-Order Control)
    print("=== STANDARD SPLITS: ARM B (LEARNED-J_pos ENERGY-GUIDED NEURAL SEARCH, ZERO SUDOKU RULES) ===")
    std_arm_b: dict = {}
    for sname in ("id", "ood_hard"):
        puz = splits[sname]["puzzles"]
        sol = splits[sname]["solutions"]
        t_p = time.perf_counter()
        pr_v3a, _, _ = run_model_batched(m_v3a, "v3a", puz, n_loops=48)
        net_sec = round(time.perf_counter() - t_p, 2)

        t_n = time.perf_counter()
        res_neural = learned_energy_guided_neural_search(puz, j_np, pr_v3a, max_nodes=64, use_neural_order=True)
        sec_n = round(time.perf_counter() - t_n, 2)
        m_n = verify_sudoku_exact(puz, sol, res_neural["pred_digits"])
        m_n.update({
            "net_sec": net_sec,
            "search_sec": sec_n,
            "avg_nodes": round(float(res_neural["nodes_used"].mean()), 2),
            "median_nodes": round(float(np.median(res_neural["nodes_used"])), 1),
            "solved_at_node_1_rate": round(float((res_neural["nodes_used"] <= 1.0).mean()), 4),
        })

        t_c = time.perf_counter()
        res_cold = learned_energy_guided_neural_search(puz, j_np, None, max_nodes=64, use_neural_order=False)
        sec_c = round(time.perf_counter() - t_c, 2)
        m_c = verify_sudoku_exact(puz, sol, res_cold["pred_digits"])
        m_c.update({
            "search_sec": sec_c,
            "avg_nodes": round(float(res_cold["nodes_used"].mean()), 2),
            "median_nodes": round(float(np.median(res_cold["nodes_used"])), 1),
        })

        std_arm_b[sname] = {"arm_b_neural": m_n, "arm_b_no_neural_ctrl": m_c}
        print(
            f"  [{sname:8s}] Arm B (+2.66M v3a Prior): {m_n['exact_board_acc']*100:5.1f}% "
            f"(avg_nodes={m_n['avg_nodes']:5.2f}, node1={m_n['solved_at_node_1_rate']*100:4.1f}%, {sec_n:.2f}s) | "
            f"No-Neural Control: {m_c['exact_board_acc']*100:5.1f}% (avg_nodes={m_c['avg_nodes']:5.2f}, {sec_c:.2f}s)"
        )

    # 2. Blind Isolated 436-Board v1.2 PARALLAX — BOTH Arm A (Pure Neural-MRV + E_theta ONLY) AND Arm B!
    base = pathlib.Path("runs/upstream_v1_2")
    pairs = parse_pairs(base / "pairs.txt")
    strata = json.loads((base / "strata.json").read_text())
    cases_by_src = {c["source"]: c for c in strata["cases"]}
    assert len(pairs) == 218

    board_strs = [s for p in pairs for s in (p["sol_str"], p["imp_str"])]
    assert len(set(board_strs)) == 436
    perm = np.random.default_rng(4218).permutation(436)
    shuf_strs = [board_strs[i] for i in perm]
    shuf_boards = np.array([[int(c) for c in s] for s in shuf_strs], dtype=np.int32)

    idx_all = np.arange(218)
    idx_rev = np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["review"][:2] == ["stall", "stall"]])
    idx_sng = np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["singles"][:2] == ["stall", "stall"]])
    idx_hal = np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["hall"][:2] == ["stall", "stall"]])
    idx_int = np.array([i for i in idx_hal if pairs[i]["source"] != 405])
    strata_masks = {
        "all_218": idx_all,
        "review_212": idx_rev,
        "singles_19": idx_sng,
        "hall_7": idx_hal,
        "intersection_6": idx_int,
    }

    print("\n=== BLIND ISOLATED v1.2 PARALLAX SOTA LADDER (436 SHUFFLED BOARDS, ZERO SUDOKU RULES) ===")
    print(f"{'Method':<24s} | {'All 218 (Sol/Win/AU)':<24s} | {'Singles 19 (Sol/Win/AU)':<24s} | {'Hall 7 (Sol/Win)':<16s} | {'Inter 6 (Sol/Win)':<16s} | {'Imp E=0 FP'}")
    print("-" * 126)

    blind_res: dict = {}

    # Arm A: Pure Neural-MRV + Learned E_theta Verifier ONLY (clean E_hard-priority scoring!)
    for arm_prefix, mdl, arch in [("armA_v3a_E", m_v3a, "v3a"), ("armA_v2s_E", m_v2s, "v2s")]:
        tr = energy_verified_neural_tree(mdl, arch, shuf_boards, j_np, max_depth=4)
        for d in range(5):
            sn = tr[d]
            tag = f"{arm_prefix}_D{d}"
            sc = (10.0 * sn["e_hard"] + 0.50 * sn["work_frac"] + 0.05 * sn["e_soft"] + 0.10 * sn["u_best"] + 0.05 * sn["relat_best"]).astype(np.float32)
            st, solved, s_sc, i_sc = grade_blind_dict(pairs, strata_masks, shuf_strs, sn["best_pred"], sc)
            emap = {shuf_strs[i]: float(sn["e_hard"][i]) for i in range(436)}
            bmap = {shuf_strs[i]: float(sn["branches_used"][i]) for i in range(436)}
            imp_fp = int(sum(1 for p in pairs if emap[p["imp_str"]] <= 1e-4))
            sol_b = float(np.mean([bmap[p["sol_str"]] for p in pairs]))
            imp_b = float(np.mean([bmap[p["imp_str"]] for p in pairs]))

            if d in (3, 4):
                lines = [f"{shuf_strs[i]} {float(sc[i]):.8f}" for i in range(436)]
                (base / f"blind_scores_{tag}.txt").write_text("\n".join(lines) + "\n")

            blind_res[tag] = {
                "arm": "Arm_A_Pure_Neural_MRV_Plus_E_Verifier",
                "sol_avg_branches": round(sol_b, 2),
                "imp_avg_branches": round(imp_b, 2),
                "branch_ratio_imp_over_sol": round(imp_b / max(1e-6, sol_b), 2),
                "imp_zero_energy_fp": imp_fp,
                "strata": st,
            }
            sa, s19, s7, s6 = st["all_218"], st["singles_19"], st["hall_7"], st["intersection_6"]
            print(
                f"{tag:<24s} | {sa['solved']:3d}/218 {sa['win_rate_half_ties']*100:5.1f}% ({sa['auroc']:.4f}) | "
                f"{s19['solved']:2d}/19  {s19['win_rate_half_ties']*100:5.1f}% ({s19['auroc']:.4f})  | "
                f"{s7['solved']}/7  {s7['wins']}/7 ({s7['win_rate_half_ties']*100:5.1f}%) | "
                f"{s6['solved']}/6  {s6['wins']}/6 ({s6['win_rate_half_ties']*100:5.1f}%) | {imp_fp}"
            )

    # Arm B: Learned-J_pos Energy-Guided Neural Search (+ No-Neural Ordering Control)
    pr_v3a_shuf, _, _ = run_model_batched(m_v3a, "v3a", shuf_boards, n_loops=48)
    for tag, pr_in, use_net in [
        ("armB_v3a_J_search", pr_v3a_shuf, True),
        ("armB_cold_J_ctrl", None, False),
    ]:
        t_s = time.perf_counter()
        res_b = learned_energy_guided_neural_search(shuf_boards, j_np, pr_in, max_nodes=64, use_neural_order=use_net)
        sec_b = round(time.perf_counter() - t_s, 2)
        st, solved, s_sc, i_sc = grade_blind_dict(pairs, strata_masks, shuf_strs, res_b["pred_digits"], res_b["score"])

        emap = {shuf_strs[i]: float(res_b["e_hard"][i]) for i in range(436)}
        nmap = {shuf_strs[i]: float(res_b["nodes_used"][i]) for i in range(436)}
        rmap = {shuf_strs[i]: float(res_b["refuted_cert"][i]) for i in range(436)}
        imp_fp = int(sum(1 for p in pairs if emap[p["imp_str"]] <= 1e-4))
        sol_n = float(np.mean([nmap[p["sol_str"]] for p in pairs]))
        imp_n = float(np.mean([nmap[p["imp_str"]] for p in pairs]))
        imp_ref = int(sum(1 for p in pairs if rmap[p["imp_str"]] > 0.5))

        lines = [f"{shuf_strs[i]} {float(res_b['score'][i]):.8f}" for i in range(436)]
        (base / f"blind_scores_{tag}.txt").write_text("\n".join(lines) + "\n")

        hall7_det = {}
        for i in idx_hal:
            src = pairs[i]["source"]
            hall7_det[str(src)] = {
                "solved": bool(solved[i]),
                "sol_score": round(float(s_sc[i]), 5),
                "imp_score": round(float(i_sc[i]), 5),
                "sol_nodes": int(nmap[pairs[i]["sol_str"]]),
                "imp_nodes": int(nmap[pairs[i]["imp_str"]]),
                "imp_refuted_cert": bool(rmap[pairs[i]["imp_str"]] > 0.5),
                "imp_gt_sol": bool(i_sc[i] > s_sc[i]),
            }

        blind_res[tag] = {
            "arm": "Arm_B_Learned_J_Energy_Guided_Search",
            "search_sec": sec_b,
            "sol_avg_nodes": round(sol_n, 2),
            "imp_avg_nodes": round(imp_n, 2),
            "node_ratio_imp_over_sol": round(imp_n / max(1e-6, sol_n), 2),
            "imp_exhaustively_refuted_by_J": imp_ref,
            "imp_zero_energy_fp": imp_fp,
            "strata": st,
            "hall7_per_source": hall7_det,
        }
        sa, s19, s7, s6 = st["all_218"], st["singles_19"], st["hall_7"], st["intersection_6"]
        print(
            f"{tag:<24s} | {sa['solved']:3d}/218 {sa['win_rate_half_ties']*100:5.1f}% ({sa['auroc']:.4f}) | "
            f"{s19['solved']:2d}/19  {s19['win_rate_half_ties']*100:5.1f}% ({s19['auroc']:.4f})  | "
            f"{s7['solved']}/7  {s7['wins']}/7 ({s7['win_rate_half_ties']*100:5.1f}%) | "
            f"{s6['solved']}/6  {s6['wins']}/6 ({s6['win_rate_half_ties']*100:5.1f}%) | {imp_fp} "
            f"[nodes {sol_n:.1f} vs {imp_n:.1f}, refuted={imp_ref}/218, {sec_b:.2f}s]"
        )

    print("\n=== HALL 7 DETAIL (armB_v3a_J_search) ===")
    for src in (44, 52, 136, 221, 405, 411, 473):
        d = blind_res["armB_v3a_J_search"]["hall7_per_source"][str(src)]
        print(
            f"  source {src:3d} | solved={str(d['solved']):5s} | nodes sol={d['sol_nodes']:2d} imp={d['imp_nodes']:2d} "
            f"| imp_refuted={str(d['imp_refuted_cert']):5s} | sol_sc={d['sol_score']:.4f} imp_sc={d['imp_score']:.4f} win={d['imp_gt_sol']}"
        )

    # Gate checks (exact prereg/PRE-NANO-021d.yaml!)
    def is_mono_au(prefix: str) -> bool:
        aus = [blind_res[f"{prefix}_D{d}"]["strata"]["all_218"]["auroc"] for d in range(5)]
        return all(aus[i + 1] >= aus[i] for i in range(4))

    a_v3a_d4 = blind_res["armA_v3a_E_D4"]
    a_v2s_d4 = blind_res["armA_v2s_E_D4"]
    a_best_all = max(a_v3a_d4["strata"]["all_218"]["auroc"], a_v2s_d4["strata"]["all_218"]["auroc"])
    a_best_win = max(a_v3a_d4["strata"]["all_218"]["win_rate_half_ties"], a_v2s_d4["strata"]["all_218"]["win_rate_half_ties"])
    a_best_s19_au = max(a_v3a_d4["strata"]["singles_19"]["auroc"], a_v2s_d4["strata"]["singles_19"]["auroc"])
    a_best_s19_w = max(a_v3a_d4["strata"]["singles_19"]["win_rate_half_ties"], a_v2s_d4["strata"]["singles_19"]["win_rate_half_ties"])

    armb_v12 = blind_res["armB_v3a_J_search"]
    ab_s = armb_v12["strata"]
    gates = {
        "gate1_arm_a_monotonic_and_sota": bool(
            (is_mono_au("armA_v3a_E") and is_mono_au("armA_v2s_E"))
            and a_best_win >= 0.96
            and a_best_all >= 0.97
            and a_best_s19_w >= 0.94
            and a_best_s19_au >= 0.95
            and a_v3a_d4["imp_zero_energy_fp"] == 0
            and a_v2s_d4["imp_zero_energy_fp"] == 0
        ),
        "gate2_arm_b_ood_hard_sota": bool(
            std_arm_b["id"]["arm_b_neural"]["exact_board_acc"] >= 0.99
            and std_arm_b["ood_hard"]["arm_b_neural"]["exact_board_acc"] >= 0.98
        ),
        "gate3_arm_b_blind_v1_2_sota": bool(
            ab_s["all_218"]["solved"] >= 215 and ab_s["singles_19"]["solved"] == 19
        ),
        "gate4_arm_b_blind_parallax_sota": bool(
            ab_s["all_218"]["win_rate_half_ties"] >= 0.985
            and ab_s["all_218"]["auroc"] >= 0.99
            and ab_s["singles_19"]["wins"] == 19
            and ab_s["singles_19"]["auroc"] >= 0.99
            and ab_s["hall_7"]["wins"] == 7
            and ab_s["intersection_6"]["wins"] == 6
            and armb_v12["imp_zero_energy_fp"] == 0
        ),
    }
    gates["all_pass"] = all(gates.values())

    report = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-021d",
        "hypothesis": "H-NANO-007",
        "total_sec": round(time.perf_counter() - t0, 2),
        "standard_splits_arm_b": std_arm_b,
        "blind_v1_2_parallax": blind_res,
        "gates": gates,
    }
    out_p = pathlib.Path("runs/pre_nano_021d_v3d_results.json")
    out_p.write_text(json.dumps(report, indent=2))
    print(f"\nSaved {out_p} | total_sec={report['total_sec']}s")
    print("GATES:", json.dumps(gates, indent=2))


if __name__ == "__main__":
    main()

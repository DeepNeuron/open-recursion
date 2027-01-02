#!/usr/bin/env python3
"""PRE-NANO-023: Experiments B & C — Titans-Scaffold x Learned-E_theta Synergy + Memory-Horizon Dial.

Zero retraining! Evaluates frozen PRE-NANO-022 checkpoints + frozen 100%-F1 learned J_pos:
  - Experiment B (Synergy):
      Plugs frozen 2.85M TitansLoopedSudoku (both M=0 scaffold mode & M=ON mode) into:
        * Arm A (Pure Neural-MRV D=0..4 + 100%-F1 learned E_theta verifier ONLY, ZERO masking)
        * Arm B (Learned-J_pos guided search, max_nodes=64, ZERO hardcoded Sudoku rules)
      Evaluates ID(500), OOD-Hard(500), and blind isolated 436-board v1.2 PARALLAX!
  - Experiment C (Memory-Horizon Dial):
      1) Loop cutoff sweep K_cut in {0, 4, 8, 12, 16, 24, 32, 48, 64} on Sudoku (K=64)
         and K_cut in {0, 1, 2, 4, 8, 12, 16, 24} on Rocket MPC (K=24):
         M_k active for k < K_cut, disabled for k >= K_cut (and reverse!).
      2) Continuous memory read-gain dial g_mem in {0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5}
         directly paralleling PR #400's Attention-Head Horizon Dial!
"""
from __future__ import annotations

import datetime
import json
import pathlib
import time

import mlx.core as mx
import numpy as np

from nano_recursion import rms_norm
from rocket_physics import AX_MAX, AY_MAX, G_ACC, rollout_rocket
from run_pre_nano_018_neural_mrv_tree import select_pivot
from run_pre_nano_020b_rocket_ood import load_or_build_varlen_rocket_splits
from run_pre_nano_020d_dim_inv_rocket import dim_invariant_rollout_features
from run_pre_nano_021b_async_energy import grade_blind_dict
from run_pre_nano_021c_energy_search import learned_energy_eval
from run_pre_nano_021d_sota_ladder import learned_energy_guided_neural_search
from run_pre_nano_022_titans_loop import TitansDimInvariantRocketMPC, TitansLoopedSudoku
from score_upstream_v1_2_blind import parse_pairs
from sudoku_data import load_or_build_sudoku_splits, verify_sudoku_exact


def run_titans_sudoku_custom(
    model: TitansLoopedSudoku,
    boards: np.ndarray,
    n_loops: int = 48,
    k_cut: int | None = None,
    reverse_cut: bool = False,
    g_mem: float = 1.0,
    bs: int = 128,
) -> tuple[np.ndarray, np.ndarray]:
    """Run TitansLoopedSudoku with exact Memory-Horizon Dial (k_cut & continuous gain g_mem)."""
    pr_l, u_l = [], []
    for s in range(0, len(boards), bs):
        xb = mx.array(boards[s : s + bs])
        B = xb.shape[0]
        x0 = model.tok_emb(xb)
        x0_init = rms_norm(x0)
        x_in = x0
        for blk in model.prelude:
            x_in = blk(x_in, x0_init, model._cos, model._sin, model._mask)
        x0_norm = rms_norm(x_in)
        h = x0_norm
        hist = [h]
        mem = model.scratchpad.init_memory(B)

        for k in range(n_loops):
            if k_cut is None:
                use_m = g_mem > 0.0
            elif not reverse_cut:
                use_m = (k < k_cut) and (g_mem > 0.0)
            else:
                use_m = (k >= k_cut) and (g_mem > 0.0)

            u = model.depth_attn(h, x0_norm, hist)
            if use_m:
                hn = rms_norm(u)
                q = model.scratchpad.wq(hn).reshape(B, 81, model.scratchpad.n_heads, model.scratchpad.head_dim).transpose(0, 2, 1, 3)
                q = model.scratchpad._l2_norm(q)
                r = (q @ mem).transpose(0, 2, 1, 3).reshape(B, 81, model.scratchpad.mem_dim)
                g = mx.sigmoid(model.scratchpad.read_gate(hn))
                u = u + (g_mem * g) * model.scratchpad.w_out(r)
            for blk in model.core:
                u = blk(u, x0_norm, model._cos, model._sin, model._mask)
            h_next = rms_norm(u)
            if use_m:
                mem, _ = model.scratchpad.write(h_next, mem, disable_memory=False)
            h = h_next
            hist = (hist + [h])[-model.depth_window :]

        lg = model._readout(h, x0_norm)
        pr = mx.softmax(lg, axis=-1)
        pc = mx.clip(pr, 1e-6, 1.0)
        ent = -mx.mean(mx.sum(pc * mx.log(pc), axis=-1), axis=-1)
        mc = 1.0 - mx.min(mx.max(pr, axis=-1), axis=-1)
        u_sc = ent + 0.35 * mc
        mx.eval(pr, u_sc)
        pr_l.append(np.asarray(pr, dtype=np.float32))
        u_l.append(np.asarray(u_sc, dtype=np.float32))
    return np.concatenate(pr_l), np.concatenate(u_l)


def run_titans_rocket_custom(
    model: TitansDimInvariantRocketMPC,
    split: dict[str, np.ndarray],
    n_loops: int = 24,
    k_cut: int | None = None,
    g_mem: float = 1.0,
) -> float:
    ist_all, w_all = split["init_states"], split["wind"]
    ax_l, ay_l = [], []
    for s in range(0, len(ist_all), 128):
        ist = mx.array(ist_all[s : s + 128])
        w = mx.array(w_all[s : s + 128])
        B, T = w.shape
        ax = mx.zeros((B, T), dtype=mx.float32)
        ay = mx.full((B, T), G_ACC, dtype=mx.float32)
        h = mx.zeros((B, T, model.d_model), dtype=mx.float32)
        mem = model.scratchpad.init_memory(B)
        for k in range(n_loops):
            use_m = (g_mem > 0.0) if k_cut is None else ((k < k_cut) and (g_mem > 0.0))
            fb, _, _, _, _, _, _ = dim_invariant_rollout_features(ax, ay, ist, w)
            fb_emb = rms_norm(model.fb_proj(fb))
            if use_m:
                hn = rms_norm(h)
                q = model.scratchpad.wq(hn).reshape(B, T, model.scratchpad.n_heads, model.scratchpad.head_dim).transpose(0, 2, 1, 3)
                q = model.scratchpad._l2_norm(q)
                r = (q @ mem).transpose(0, 2, 1, 3).reshape(B, T, model.scratchpad.mem_dim)
                g = mx.sigmoid(model.scratchpad.read_gate(hn))
                h_mem = h + (g_mem * g) * model.scratchpad.w_out(r)
            else:
                h_mem = h
            u = fb_emb + model.state_mix(mx.concatenate([rms_norm(h_mem), fb_emb], axis=-1))
            for blk in model.core:
                u = blk(u)
            h_next = rms_norm(u)
            if use_m:
                mem, _ = model.scratchpad.write(h_next, mem, disable_memory=False)
            h = h_next
            d_raw = model.delta_head(h)
            ax = mx.clip(ax + mx.tanh(d_raw[:, :, 0]) * 0.40, -AX_MAX, AX_MAX)
            ay = mx.clip(ay + mx.tanh(d_raw[:, :, 1]) * 0.55, 0.0, AY_MAX)
        mx.eval(ax, ay)
        ax_l.append(np.asarray(ax, dtype=np.float32))
        ay_l.append(np.asarray(ay, dtype=np.float32))
    ax_p, ay_p = np.concatenate(ax_l), np.concatenate(ay_l)
    safe = sum(
        int(rollout_rocket(ist_all[i, 0], ist_all[i, 1], ist_all[i, 2], ist_all[i, 3], w_all[i], ax_p[i], ay_p[i], ist_all[i, 4])["safe_landing"])
        for i in range(len(ist_all))
    )
    return round(safe / len(ist_all), 4)


def arm_a_tree_titans(
    model: TitansLoopedSudoku,
    puzzles: np.ndarray,
    j_np: np.ndarray,
    g_mem: float = 0.0,
    max_depth: int = 4,
    k_branch: int = 24,
    k_leaf: int = 48,
    beam_width: int = 8,
) -> dict[int, dict]:
    """Arm A (Pure Neural-MRV + Learned E_theta Verifier ONLY, ZERO candidate masking) for TitansLoopedSudoku."""
    N = len(puzzles)
    pr0, u0 = run_titans_sudoku_custom(model, puzzles, n_loops=k_leaf, g_mem=g_mem)
    eh0, es0, pred0 = learned_energy_eval(puzzles, pr0, j_np)

    best_eh, best_es, best_u, best_pred = eh0.copy(), es0.copy(), u0.copy(), pred0.copy()
    branches_used = np.ones((N,), dtype=np.float32)

    def snap(d: int) -> dict:
        max_b = float(1 + sum(min(2**k, 2 * beam_width) for k in range(1, d + 1)))
        wf = branches_used / max_b
        sc = (10.0 * best_eh + 0.50 * wf + 0.05 * best_es + 0.10 * best_u).astype(np.float32)
        return {
            "best_pred": best_pred.copy(),
            "e_hard": best_eh.copy(),
            "branches_used": branches_used.copy(),
            "score": sc,
            "avg_branches": round(float(branches_used.mean()), 2),
        }

    results = {0: snap(0)}
    frontier = {i: [(puzzles[i], pr0[i], float(eh0[i] + 0.05 * es0[i]))] for i in range(N) if best_eh[i] > 1e-4}

    for d in range(1, max_depth + 1):
        c_idx, c_boards = [], []
        for i, nodes in frontier.items():
            if best_eh[i] <= 1e-4:
                continue
            for b_arr, p_arr, _ in sorted(nodes, key=lambda x: x[2])[:beam_width]:
                piv, d1, d2, _ = select_pivot(b_arr, p_arr, mode="neural_mrv")
                if piv < 0:
                    continue
                for cand in (d1, d2):
                    nb = b_arr.copy()
                    nb[piv] = cand
                    c_idx.append(i)
                    c_boards.append(nb)
        if not c_boards:
            results[d] = snap(d)
            continue
        cb_np = np.stack(c_boards, axis=0)
        pr_c, u_c = run_titans_sudoku_custom(model, cb_np, n_loops=(k_leaf if d == max_depth else k_branch), g_mem=g_mem)
        eh_c, es_c, pred_c = learned_energy_eval(cb_np, pr_c, j_np)

        next_f: dict[int, list] = {}
        for k_i, p_i in enumerate(c_idx):
            branches_used[p_i] += 1.0
            eh, es, u = float(eh_c[k_i]), float(es_c[k_i]), float(u_c[k_i])
            r_new = 10.0 * eh + 0.05 * es + 0.10 * u
            r_old = float(10.0 * best_eh[p_i] + 0.05 * best_es[p_i] + 0.10 * best_u[p_i])
            if r_new < r_old:
                best_eh[p_i], best_es[p_i], best_u[p_i], best_pred[p_i] = eh, es, u, pred_c[k_i]
            if best_eh[p_i] > 1e-4:
                next_f.setdefault(p_i, []).append((cb_np[k_i], pr_c[k_i], r_new))
        frontier = {p_i: ns for p_i, ns in next_f.items() if best_eh[p_i] > 1e-4}
        results[d] = snap(d)
    return results


def main() -> None:
    t0 = time.perf_counter()
    splits = load_or_build_sudoku_splits("runs/sudoku_splits_v1.npz")
    rk_splits = load_or_build_varlen_rocket_splits()
    j_np = np.load("runs/pre_nano_021b_learned_J_pos.npy").astype(np.float32)

    m_sud = TitansLoopedSudoku()
    m_sud.load_weights("runs/pre_nano_022_titans_sudoku.safetensors")
    m_rk = TitansDimInvariantRocketMPC()
    m_rk.load_weights("runs/pre_nano_022_titans_rocket.safetensors")
    mx.eval(m_sud.parameters(), m_rk.parameters())

    # =========================================================================
    # EXPERIMENT C: MEMORY-HORIZON DIAL (K_cut & Continuous Read-Gain g_mem)
    # =========================================================================
    print("=== EXPERIMENT C: MEMORY-HORIZON DIAL (ZERO RETRAINING) ===")
    sud_kcut_fwd, sud_kcut_rev = {}, {}
    for kc in (0, 4, 8, 12, 16, 24, 32, 48, 64):
        pr_id, _ = run_titans_sudoku_custom(m_sud, splits["id"]["puzzles"], n_loops=64, k_cut=kc, reverse_cut=False)
        pr_hd, _ = run_titans_sudoku_custom(m_sud, splits["ood_hard"]["puzzles"], n_loops=64, k_cut=kc, reverse_cut=False)
        aid = verify_sudoku_exact(splits["id"]["puzzles"], splits["id"]["solutions"], np.argmax(pr_id, axis=-1) + 1)["exact_board_acc"]
        ahd = verify_sudoku_exact(splits["ood_hard"]["puzzles"], splits["ood_hard"]["solutions"], np.argmax(pr_hd, axis=-1) + 1)["exact_board_acc"]
        sud_kcut_fwd[str(kc)] = {"id": round(aid, 4), "ood_hard": round(ahd, 4)}

        pr_hd_r, _ = run_titans_sudoku_custom(m_sud, splits["ood_hard"]["puzzles"], n_loops=64, k_cut=kc, reverse_cut=True)
        ahd_r = verify_sudoku_exact(splits["ood_hard"]["puzzles"], splits["ood_hard"]["solutions"], np.argmax(pr_hd_r, axis=-1) + 1)["exact_board_acc"]
        sud_kcut_rev[str(kc)] = {"ood_hard": round(ahd_r, 4)}
        print(f"  [Sudoku K=64] K_cut={kc:2d} (ON k<{kc:2d}) | ID={aid*100:5.1f}% OOD-Hard={ahd*100:5.1f}% | Reverse (ON k>={kc:2d}) OOD-Hard={ahd_r*100:5.1f}%")

    sud_gmem = {}
    for gm in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
        pr_id, _ = run_titans_sudoku_custom(m_sud, splits["id"]["puzzles"], n_loops=64, g_mem=gm)
        pr_hd, _ = run_titans_sudoku_custom(m_sud, splits["ood_hard"]["puzzles"], n_loops=64, g_mem=gm)
        aid = verify_sudoku_exact(splits["id"]["puzzles"], splits["id"]["solutions"], np.argmax(pr_id, axis=-1) + 1)["exact_board_acc"]
        ahd = verify_sudoku_exact(splits["ood_hard"]["puzzles"], splits["ood_hard"]["solutions"], np.argmax(pr_hd, axis=-1) + 1)["exact_board_acc"]
        sud_gmem[f"{gm:.2f}"] = {"id": round(aid, 4), "ood_hard": round(ahd, 4)}
        print(f"  [Sudoku K=64] g_mem={gm:4.2f} | ID={aid*100:5.1f}% OOD-Hard={ahd*100:5.1f}%")

    rk_kcut, rk_gmem = {}, {}
    for kc in (0, 1, 2, 4, 8, 12, 16, 24):
        rm = run_titans_rocket_custom(m_rk, rk_splits["ood_med_22"], n_loops=24, k_cut=kc)
        rh = run_titans_rocket_custom(m_rk, rk_splits["ood_hard_28"], n_loops=24, k_cut=kc)
        rk_kcut[str(kc)] = {"ood_med": rm, "ood_hard": rh}
        print(f"  [Rocket K=24] K_cut={kc:2d} | OOD-Med={rm*100:5.1f}% OOD-Hard={rh*100:5.1f}%")
    for gm in (0.0, 0.5, 1.0, 1.5, 2.0):
        rh = run_titans_rocket_custom(m_rk, rk_splits["ood_hard_28"], n_loops=24, g_mem=gm)
        rk_gmem[f"{gm:.2f}"] = {"ood_hard": rh}
        print(f"  [Rocket K=24] g_mem={gm:4.2f} | OOD-Hard={rh*100:5.1f}%")

    # =========================================================================
    # EXPERIMENT B: TITANS-SCAFFOLD (M=0 & M=ON) x LEARNED-E_theta SYNERGY!
    # =========================================================================
    print("\n=== EXPERIMENT B: TITANS-SCAFFOLD x 100%-F1 LEARNED E_theta SYNERGY (ZERO SUDOKU RULES) ===")
    base = pathlib.Path("runs/upstream_v1_2")
    pairs = parse_pairs(base / "pairs.txt")
    strata = json.loads((base / "strata.json").read_text())
    cases_by_src = {c["source"]: c for c in strata["cases"]}
    bstrs = [s for p in pairs for s in (p["sol_str"], p["imp_str"])]
    perm = np.random.default_rng(4218).permutation(436)
    sstrs = [bstrs[i] for i in perm]
    sarr = np.array([[int(c) for c in s] for s in sstrs], dtype=np.int32)
    masks = {
        "all_218": np.arange(218),
        "review_212": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["review"][:2] == ["stall", "stall"]]),
        "singles_19": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["singles"][:2] == ["stall", "stall"]]),
        "hall_7": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["hall"][:2] == ["stall", "stall"]]),
        "intersection_6": np.array([i for i in range(218) if cases_by_src[pairs[i]["source"]]["hall"][:2] == ["stall", "stall"] and pairs[i]["source"] != 405]),
    }

    synergy_res: dict = {}
    for mode_tag, gm in [("titans_M0_scaffold", 0.0), ("titans_MON", 1.0)]:
        # Standard OOD-Hard(500) & ID(500) Arm A
        tr_ood = arm_a_tree_titans(m_sud, splits["ood_hard"]["puzzles"], j_np, g_mem=gm, max_depth=4)
        tr_id = arm_a_tree_titans(m_sud, splits["id"]["puzzles"], j_np, g_mem=gm, max_depth=2)
        m_id = verify_sudoku_exact(splits["id"]["puzzles"], splits["id"]["solutions"], tr_id[2]["best_pred"])["exact_board_acc"]
        ood_by_d = {
            f"D{d}": {
                "exact": verify_sudoku_exact(splits["ood_hard"]["puzzles"], splits["ood_hard"]["solutions"], tr_ood[d]["best_pred"])["exact_board_acc"],
                "avg_b": tr_ood[d]["avg_branches"],
            }
            for d in range(5)
        }
        # Standard OOD-Hard(500) Arm B (64 nodes)
        pr_ood, _ = run_titans_sudoku_custom(m_sud, splits["ood_hard"]["puzzles"], n_loops=48, g_mem=gm)
        res_b_ood = learned_energy_guided_neural_search(splits["ood_hard"]["puzzles"], j_np, pr_ood, max_nodes=64, use_neural_order=True)
        armb_ood = verify_sudoku_exact(splits["ood_hard"]["puzzles"], splits["ood_hard"]["solutions"], res_b_ood["pred_digits"])["exact_board_acc"]
        armb_ood_nodes = round(float(res_b_ood["nodes_used"].mean()), 2)

        print(
            f"  [{mode_tag}] ID(D2)={m_id*100:.1f}% | ArmA OOD-Hard: "
            + " -> ".join(f"D{d}={ood_by_d[f'D{d}']['exact']*100:.1f}%" for d in range(5))
            + f" (avg_b={ood_by_d['D4']['avg_b']:.2f}) | ArmB(64n) OOD-Hard={armb_ood*100:.1f}% (avg_n={armb_ood_nodes:.2f})"
        )

        # Blind 436-board v1.2 Arm A & Arm B
        tr_v12 = arm_a_tree_titans(m_sud, sarr, j_np, g_mem=gm, max_depth=4)
        v12_arm_a = {}
        for d in range(5):
            st, _, _, _ = grade_blind_dict(pairs, masks, sstrs, tr_v12[d]["best_pred"], tr_v12[d]["score"])
            emap = {sstrs[i]: float(tr_v12[d]["e_hard"][i]) for i in range(436)}
            imp_fp = int(sum(1 for p in pairs if emap[p["imp_str"]] <= 1e-4))
            v12_arm_a[f"D{d}"] = {"strata": st, "imp_zero_energy_fp": imp_fp, "avg_branches": tr_v12[d]["avg_branches"]}
            if d in (3, 4):
                sa, s19, s7, s6 = st["all_218"], st["singles_19"], st["hall_7"], st["intersection_6"]
                print(
                    f"    ArmA {mode_tag} D{d} | All218: {sa['solved']:3d}/218 {sa['win_rate_half_ties']*100:5.1f}% ({sa['auroc']:.4f}) | "
                    f"Sng19: {s19['solved']:2d}/19 {s19['win_rate_half_ties']*100:5.1f}% ({s19['auroc']:.4f}) | H7={s7['wins']}/7 I6={s6['wins']}/6 | FP={imp_fp}"
                )
        if mode_tag == "titans_M0_scaffold":
            for d in (3, 4):
                lines = [f"{sstrs[i]} {float(tr_v12[d]['score'][i]):.8f}" for i in range(436)]
                (base / f"blind_scores_armA_titansM0_E_D{d}.txt").write_text("\n".join(lines) + "\n")

        pr_v12, _ = run_titans_sudoku_custom(m_sud, sarr, n_loops=48, g_mem=gm)
        res_b_v12 = learned_energy_guided_neural_search(sarr, j_np, pr_v12, max_nodes=64, use_neural_order=True)
        st_b, _, _, _ = grade_blind_dict(pairs, masks, sstrs, res_b_v12["pred_digits"], res_b_v12["score"])
        emap_b = {sstrs[i]: float(res_b_v12["e_hard"][i]) for i in range(436)}
        imp_fp_b = int(sum(1 for p in pairs if emap_b[p["imp_str"]] <= 1e-4))
        if mode_tag == "titans_M0_scaffold":
            lines = [f"{sstrs[i]} {float(res_b_v12['score'][i]):.8f}" for i in range(436)]
            (base / "blind_scores_armB_titansM0_J_search.txt").write_text("\n".join(lines) + "\n")
        sa, s19, s7, s6 = st_b["all_218"], st_b["singles_19"], st_b["hall_7"], st_b["intersection_6"]
        print(
            f"    ArmB {mode_tag} 64n | All218: {sa['solved']:3d}/218 {sa['win_rate_half_ties']*100:5.1f}% ({sa['auroc']:.4f}) | "
            f"Sng19: {s19['solved']:2d}/19 {s19['win_rate_half_ties']*100:5.1f}% ({s19['auroc']:.4f}) | H7={s7['wins']}/7 I6={s6['wins']}/6 | FP={imp_fp_b}"
        )

        synergy_res[mode_tag] = {
            "id_d2": m_id,
            "arm_a_ood_hard": ood_by_d,
            "arm_b_ood_hard": {"exact": armb_ood, "avg_nodes": armb_ood_nodes},
            "blind_v1_2_arm_a": v12_arm_a,
            "blind_v1_2_arm_b": {"strata": st_b, "imp_zero_energy_fp": imp_fp_b, "avg_nodes": round(float(res_b_v12["nodes_used"].mean()), 2)},
        }

    # Gate checks (exact prereg/PRE-NANO-023.yaml!)
    m0 = synergy_res["titans_M0_scaffold"]
    m0_a4 = m0["blind_v1_2_arm_a"]["D4"]["strata"]["all_218"]
    m0_b = m0["blind_v1_2_arm_b"]["strata"]["all_218"]
    ood_kcut_vals = [sud_kcut_fwd[str(kc)]["ood_hard"] for kc in (0, 4, 8, 12, 16, 24, 32, 48, 64)]
    ood_gmem_vals = [sud_gmem[f"{gm:.2f}"]["ood_hard"] for gm in (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0)]
    gates = {
        "gate1_synergy_arm_a_record": bool(
            m0["arm_a_ood_hard"]["D4"]["exact"] >= 0.90 and m0_a4["solved"] >= 206 and m0_a4["auroc"] >= 0.98
        ),
        "gate2_synergy_arm_b_record": bool(
            m0["arm_b_ood_hard"]["exact"] >= 0.94 and m0_b["solved"] >= 211
        ),
        "gate3_memory_horizon_dial_structure": bool(
            (max(ood_kcut_vals) - min(ood_kcut_vals) >= 0.025) or (max(ood_gmem_vals) - min(ood_gmem_vals) >= 0.03)
        ),
    }
    gates["all_pass"] = all(gates.values())

    report = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-023",
        "hypothesis": "H-NANO-008",
        "total_sec": round(time.perf_counter() - t0, 2),
        "experiment_c_memory_horizon_dial": {
            "sudoku_k_cut_fwd": sud_kcut_fwd,
            "sudoku_k_cut_rev": sud_kcut_rev,
            "sudoku_g_mem": sud_gmem,
            "rocket_k_cut": rk_kcut,
            "rocket_g_mem": rk_gmem,
        },
        "experiment_b_synergy": synergy_res,
        "gates": gates,
    }
    out_p = pathlib.Path("runs/pre_nano_023_synergy_dial_results.json")
    out_p.write_text(json.dumps(report, indent=2))
    print(f"\nSaved {out_p} | total_sec={report['total_sec']}s")
    print("GATES:", json.dumps(gates, indent=2))


if __name__ == "__main__":
    main()

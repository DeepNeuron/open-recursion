#!/usr/bin/env python3
"""PRE-NANO-024: Experiment A — 3-Seed Publication Replication (seeds 42, 123, 777).

Runs completely independent end-to-end training & blind evaluation for seeds 123 and 777
(combining with saved seed=42 records from PRE-NANO-021b, 022, 023) across all 3 flagship systems:
  1. Zero-Rule Energy Discovery J_pos (729x729, ZERO peer mask, 1200 steps)
  2. Titans-Loop 2D Rocket MPC (2.64M, 1600 steps, K=1..24 + M=0 causal ablation + Physical PARALLAX)
  3. Titans-Loop Hard 9x9 Sudoku (2.85M, 2000 steps, D0 K=8..64 + M=0 causal ablation + blind v1.2 D0
     surprise + Arm A pure Neural-MRV verified by that seed's own J_pos + Arm B 64-node J-search!)

Computes exact 3-seed mean +/- sample std for every headline table in the Hexagon/arXiv manuscript.
"""
from __future__ import annotations

import datetime
import json
import math
import pathlib
import time

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from nano_recursion import count_parameters
from nano_recursion_v2 import PolarExpressANVIL, TailEMA
from run_pre_nano_020b_rocket_ood import load_or_build_varlen_rocket_splits
from run_pre_nano_020d_dim_inv_rocket import physics_loss_dim_inv
from run_pre_nano_021b_async_energy import grade_blind_dict, train_exact_energy_j
from run_pre_nano_021d_sota_ladder import learned_energy_guided_neural_search
from run_pre_nano_022_titans_loop import (
    TitansDimInvariantRocketMPC,
    TitansLoopedSudoku,
    eval_rocket_parallax,
    eval_rocket_titans,
)
from run_pre_nano_023_synergy_and_dial import arm_a_tree_titans, run_titans_sudoku_custom
from score_upstream_v1_2_blind import parse_pairs
from sudoku_data import load_or_build_sudoku_splits, verify_sudoku_exact


def run_one_seed(seed: int, sud_splits: dict, rk_splits: dict, pairs: list, masks: dict, sstrs: list, sarr: np.ndarray) -> dict:
    t0 = time.perf_counter()
    print(f"\n==================== RUNNING INDEPENDENT SEED {seed} ====================", flush=True)
    puz_tr = sud_splits["train"]["puzzles"]
    sol_tr = sud_splits["train"]["solutions"] - 1

    # 1. Stage-1 Zero-Rule Energy Discovery (seed-independent J_pos!)
    j_np, s1_audit = train_exact_energy_j(sol_tr, steps=1200, seed=seed)

    # 2. Titans-Loop 2D Rocket MPC (2.64M, 1600 steps)
    buckets = [rk_splits["train_10"], rk_splits["train_12"], rk_splits["train_14"], rk_splits["train_16"]]
    mx.random.seed(seed)
    rng_r = np.random.default_rng(seed)
    rk_m = TitansDimInvariantRocketMPC()
    opt_r = PolarExpressANVIL(muon_lr=0.012, adam_lr=1.5e-3, weight_decay=0.01)
    ema_r = TailEMA(decay=0.985)
    steps_r, bs = 1600, 64
    warm_r, dec_r = 80, int(0.78 * steps_r)

    def loss_r(m, ist, w, axg, ayg, k_tr: int):
        _, _, traj, _, _, _ = m(ist, w, n_loops=k_tr, return_all=True)
        ws = [0.6 ** (k_tr - 1 - i) for i in range(k_tr)]
        wsum = sum(ws)
        tot = mx.array(0.0)
        for wt, (ak, yk) in zip(ws, traj):
            tot = tot + (wt / wsum) * physics_loss_dim_inv(ak, yk, ist, w, axg, ayg)
        return tot

    vg_r = nn.value_and_grad(rk_m, loss_r)
    tr0 = time.perf_counter()
    for step in range(1, steps_r + 1):
        lr_s = step / warm_r if step <= warm_r else (1.0 if step <= dec_r else 0.08 + 0.92 * 0.5 * (1.0 + math.cos(math.pi * (step - dec_r) / max(1, steps_r - dec_r))))
        b = buckets[step % len(buckets)]
        idx = rng_r.integers(0, len(b["init_states"]), size=bs)
        loss, grads = vg_r(rk_m, mx.array(b["init_states"][idx]), mx.array(b["wind"][idx]), mx.array(b["ax"][idx]), mx.array(b["ay"][idx]), int(rng_r.integers(6, 11)))
        opt_r.update(rk_m, grads, lr_scale=lr_s)
        if step >= dec_r:
            ema_r.update(rk_m)
            mx.eval(loss, rk_m.parameters(), opt_r.state, ema_r.shadow)
        else:
            mx.eval(loss, rk_m.parameters(), opt_r.state)
    ema_r.apply(rk_m)
    mx.eval(rk_m.parameters())
    rk_sec = round(time.perf_counter() - tr0, 1)

    rk_eval = {}
    for k in (1, 2, 4, 8, 12, 16, 24):
        rk_eval[str(k)] = {
            "id": eval_rocket_titans(rk_m, rk_splits["id_16"], n_loops=k)[0]["safe_landing_rate"],
            "ood_med": eval_rocket_titans(rk_m, rk_splits["ood_med_22"], n_loops=k)[0]["safe_landing_rate"],
            "ood_hard": eval_rocket_titans(rk_m, rk_splits["ood_hard_28"], n_loops=k)[0]["safe_landing_rate"],
        }
    rk_off_h = eval_rocket_titans(rk_m, rk_splits["ood_hard_28"], n_loops=16, disable_memory=True)[0]["safe_landing_rate"]
    px_id = eval_rocket_parallax(rk_m, rk_splits["id_16"], n_loops=16)["abort_score"]["auroc"]
    px_med = eval_rocket_parallax(rk_m, rk_splits["ood_med_22"], n_loops=16)["abort_score"]["auroc"]
    px_hard = eval_rocket_parallax(rk_m, rk_splits["ood_hard_28"], n_loops=16)["abort_score"]["auroc"]
    print(
        f"  [Seed {seed} ROCKET in {rk_sec}s] ID@16={rk_eval['16']['id']*100:.1f}% | "
        f"OOD-Med@16={rk_eval['16']['ood_med']*100:.1f}% | "
        f"OOD-Hard K2={rk_eval['2']['ood_hard']*100:.1f}% -> K16={rk_eval['16']['ood_hard']*100:.1f}% (M=0:{rk_off_h*100:.1f}%) -> K24={rk_eval['24']['ood_hard']*100:.1f}% | "
        f"PARALLAX=({px_id:.4f},{px_med:.4f},{px_hard:.4f})",
        flush=True,
    )

    # 3. Titans-Loop Hard 9x9 Sudoku (2.85M, 2000 steps)
    mx.random.seed(seed)
    rng_s = np.random.default_rng(seed)
    sk_m = TitansLoopedSudoku()
    opt_s = PolarExpressANVIL(muon_lr=0.022, adam_lr=1.8e-3, weight_decay=0.015)
    ema_s = TailEMA(decay=0.985)
    steps_s = 2000
    warm_s, ema_st = 100, int(0.75 * steps_s)

    def ce_bw(logits, targets, blank_m):
        return mx.mean(nn.losses.cross_entropy(logits, targets, reduction="none") * (1.0 + 2.0 * blank_m))

    def loss_s(m, xb, yb, blank_m, wk: int):
        _, traj, fp = m(xb, n_loops=6, warmup_loops=wk, return_trajectory=True)
        return 0.55 * ce_bw(traj[-1], yb, blank_m) + 0.30 * ce_bw(traj[-2], yb, blank_m) + 0.15 * ce_bw(traj[-3], yb, blank_m) + 0.05 * fp

    vg_s = nn.value_and_grad(sk_m, loss_s)
    ts0 = time.perf_counter()
    for step in range(1, steps_s + 1):
        lr_s = step / warm_s if step <= warm_s else 0.08 + 0.92 * 0.5 * (1.0 + math.cos(math.pi * (step - warm_s) / max(1, steps_s - warm_s)))
        idx = rng_s.integers(0, len(puz_tr), size=bs)
        xb_np = puz_tr[idx]
        loss, grads = vg_s(sk_m, mx.array(xb_np), mx.array(sol_tr[idx]), mx.array((xb_np == 0).astype(np.float32)), int(rng_s.integers(4, 21)))
        opt_s.update(sk_m, grads, lr_scale=lr_s)
        if step >= ema_st:
            ema_s.update(sk_m)
        mx.eval(loss, sk_m.parameters())
    ema_s.apply(sk_m)
    mx.eval(sk_m.parameters())
    sk_sec = round(time.perf_counter() - ts0, 1)

    # Single-pass D0 K=64 (M=ON vs M=OFF causal ablation!)
    pr_id_on, _ = run_titans_sudoku_custom(sk_m, sud_splits["id"]["puzzles"], n_loops=64, g_mem=1.0)
    pr_id_off, _ = run_titans_sudoku_custom(sk_m, sud_splits["id"]["puzzles"], n_loops=64, g_mem=0.0)
    pr_hd_on, _ = run_titans_sudoku_custom(sk_m, sud_splits["ood_hard"]["puzzles"], n_loops=64, g_mem=1.0)
    pr_hd_off, _ = run_titans_sudoku_custom(sk_m, sud_splits["ood_hard"]["puzzles"], n_loops=64, g_mem=0.0)

    id_on = verify_sudoku_exact(sud_splits["id"]["puzzles"], sud_splits["id"]["solutions"], np.argmax(pr_id_on, axis=-1) + 1)["exact_board_acc"]
    id_off = verify_sudoku_exact(sud_splits["id"]["puzzles"], sud_splits["id"]["solutions"], np.argmax(pr_id_off, axis=-1) + 1)["exact_board_acc"]
    hd_on = verify_sudoku_exact(sud_splits["ood_hard"]["puzzles"], sud_splits["ood_hard"]["solutions"], np.argmax(pr_hd_on, axis=-1) + 1)["exact_board_acc"]
    hd_off = verify_sudoku_exact(sud_splits["ood_hard"]["puzzles"], sud_splits["ood_hard"]["solutions"], np.argmax(pr_hd_off, axis=-1) + 1)["exact_board_acc"]

    # Blind v1.2 D0 memory surprise & dh_last
    pd_l, dh_l, sp_l = [], [], []
    for s in range(0, 436, 64):
        lg, dh, sp, _ = sk_m(mx.array(sarr[s : s + 64]), n_loops=48, return_diagnostics=True, disable_memory=False)
        pd = mx.argmax(lg, axis=-1) + 1
        mx.eval(pd, dh, sp)
        pd_l.append(np.asarray(pd, dtype=np.int32))
        dh_l.append(np.asarray(dh, dtype=np.float32))
        sp_l.append(np.asarray(sp, dtype=np.float32))
    pd_d0 = np.concatenate(pd_l)
    st_dh, _, _, _ = grade_blind_dict(pairs, masks, sstrs, pd_d0, np.concatenate(dh_l))
    st_sp, _, _, _ = grade_blind_dict(pairs, masks, sstrs, pd_d0, np.concatenate(sp_l))

    # Arm A (Pure Neural-MRV D=0..4 + seed-own learned J_pos, ZERO candidate masking!)
    tr_ood = arm_a_tree_titans(sk_m, sud_splits["ood_hard"]["puzzles"], j_np, g_mem=0.0, max_depth=4)
    arma_ood_d4 = verify_sudoku_exact(sud_splits["ood_hard"]["puzzles"], sud_splits["ood_hard"]["solutions"], tr_ood[4]["best_pred"])["exact_board_acc"]
    tr_v12 = arm_a_tree_titans(sk_m, sarr, j_np, g_mem=0.0, max_depth=4)
    st_a3, _, _, _ = grade_blind_dict(pairs, masks, sstrs, tr_v12[3]["best_pred"], tr_v12[3]["score"])
    st_a4, _, _, _ = grade_blind_dict(pairs, masks, sstrs, tr_v12[4]["best_pred"], tr_v12[4]["score"])
    emap_a4 = {sstrs[i]: float(tr_v12[4]["e_hard"][i]) for i in range(436)}
    fp_a4 = int(sum(1 for p in pairs if emap_a4[p["imp_str"]] <= 1e-4))

    # Arm B (64-node Learned-J_pos Neural Search, ZERO hardcoded Sudoku rules!)
    pr_ood48, _ = run_titans_sudoku_custom(sk_m, sud_splits["ood_hard"]["puzzles"], n_loops=48, g_mem=0.0)
    res_b_ood = learned_energy_guided_neural_search(sud_splits["ood_hard"]["puzzles"], j_np, pr_ood48, max_nodes=64, use_neural_order=True)
    armb_ood = verify_sudoku_exact(sud_splits["ood_hard"]["puzzles"], sud_splits["ood_hard"]["solutions"], res_b_ood["pred_digits"])["exact_board_acc"]

    pr_v1248, _ = run_titans_sudoku_custom(sk_m, sarr, n_loops=48, g_mem=0.0)
    res_b_v12 = learned_energy_guided_neural_search(sarr, j_np, pr_v1248, max_nodes=64, use_neural_order=True)
    st_b, _, _, _ = grade_blind_dict(pairs, masks, sstrs, res_b_v12["pred_digits"], res_b_v12["score"])
    emap_b = {sstrs[i]: float(res_b_v12["e_hard"][i]) for i in range(436)}
    fp_b = int(sum(1 for p in pairs if emap_b[p["imp_str"]] <= 1e-4))

    print(
        f"  [Seed {seed} SUDOKU in {sk_sec}s] D0 K64: ID={id_on*100:.1f}%/{id_off*100:.1f}% | "
        f"OOD-Hard M_ON={hd_on*100:.1f}% -> M_OFF={hd_off*100:.1f}% (delta={(hd_off-hd_on)*100:+.1f} pp) | "
        f"D0 Blind dh={st_dh['all_218']['auroc']:.4f} surp={st_sp['all_218']['auroc']:.4f}",
        flush=True,
    )
    print(
        f"  [Seed {seed} SYNERGY] ArmA D4: OOD={arma_ood_d4*100:.1f}%, v1.2={st_a4['all_218']['solved']}/218 "
        f"({st_a4['all_218']['win_rate_half_ties']*100:.1f}%, AU={st_a4['all_218']['auroc']:.4f}, Sng19 AU={st_a4['singles_19']['auroc']:.4f}, FP={fp_a4}) | "
        f"ArmB 64n: OOD={armb_ood*100:.1f}%, v1.2={st_b['all_218']['solved']}/218 "
        f"({st_b['all_218']['win_rate_half_ties']*100:.1f}%, AU={st_b['all_218']['auroc']:.4f}, Sng19={st_b['singles_19']['solved']}/19 AU={st_b['singles_19']['auroc']:.4f}, FP={fp_b})",
        flush=True,
    )

    return {
        "seed": seed,
        "total_sec": round(time.perf_counter() - t0, 1),
        "stage1_f1": s1_audit["f1"],
        "stage1_fp": s1_audit["fp"],
        "rocket": {
            "id_k16": rk_eval["16"]["id"],
            "ood_med_k12": rk_eval["12"]["ood_med"],
            "ood_med_k16": rk_eval["16"]["ood_med"],
            "ood_hard_k2": rk_eval["2"]["ood_hard"],
            "ood_hard_k16_on": rk_eval["16"]["ood_hard"],
            "ood_hard_k16_off": rk_off_h,
            "ood_hard_k24": rk_eval["24"]["ood_hard"],
            "parallax_min_auroc": min(px_id, px_med, px_hard),
        },
        "sudoku": {
            "id_k64_on": id_on,
            "id_k64_off": id_off,
            "ood_hard_d0_on": hd_on,
            "ood_hard_d0_off": hd_off,
            "d0_off_minus_on_pp": round((hd_off - hd_on) * 100.0, 2),
            "blind_d0_solved": st_dh["all_218"]["solved"],
            "blind_d0_dh_auroc": st_dh["all_218"]["auroc"],
            "blind_d0_surp_auroc": st_sp["all_218"]["auroc"],
            "armA_d4_ood_hard": arma_ood_d4,
            "armA_d3_v12_all_auroc": st_a3["all_218"]["auroc"],
            "armA_d3_v12_sng19_auroc": st_a3["singles_19"]["auroc"],
            "armA_d4_v12_solved": st_a4["all_218"]["solved"],
            "armA_d4_v12_win": st_a4["all_218"]["win_rate_half_ties"],
            "armA_d4_v12_all_auroc": st_a4["all_218"]["auroc"],
            "armA_d4_v12_sng19_auroc": st_a4["singles_19"]["auroc"],
            "armA_d4_fp": fp_a4,
            "armB_ood_hard": armb_ood,
            "armB_v12_solved": st_b["all_218"]["solved"],
            "armB_v12_win": st_b["all_218"]["win_rate_half_ties"],
            "armB_v12_all_auroc": st_b["all_218"]["auroc"],
            "armB_v12_sng19_solved": st_b["singles_19"]["solved"],
            "armB_v12_sng19_auroc": st_b["singles_19"]["auroc"],
            "armB_fp": fp_b,
        },
    }


def load_seed42_record() -> dict:
    d21b = json.loads(pathlib.Path("runs/pre_nano_021b_v3b_results.json").read_text())
    d22 = json.loads(pathlib.Path("runs/pre_nano_022_titans_loop_results.json").read_text())
    d23 = json.loads(pathlib.Path("runs/pre_nano_023_synergy_dial_results.json").read_text())
    rk = d22["rocket"]
    sk = d22["sudoku"]
    m0 = d23["experiment_b_synergy"]["titans_M0_scaffold"]
    a3 = m0["blind_v1_2_arm_a"]["D3"]["strata"]
    a4 = m0["blind_v1_2_arm_a"]["D4"]["strata"]
    ab = m0["blind_v1_2_arm_b"]["strata"]
    return {
        "seed": 42,
        "total_sec": 0.0,
        "stage1_f1": d21b["stage1_exact_discovery"]["f1"],
        "stage1_fp": d21b["stage1_exact_discovery"]["fp"],
        "rocket": {
            "id_k16": rk["loop_eval"]["id"]["16"]["safe_landing_rate"],
            "ood_med_k12": rk["loop_eval"]["ood_med"]["12"]["safe_landing_rate"],
            "ood_med_k16": rk["loop_eval"]["ood_med"]["16"]["safe_landing_rate"],
            "ood_hard_k2": rk["loop_eval"]["ood_hard"]["2"]["safe_landing_rate"],
            "ood_hard_k16_on": rk["loop_eval"]["ood_hard"]["16"]["safe_landing_rate"],
            "ood_hard_k16_off": rk["causal_ablation_k16"]["ood_hard"]["mem_off"],
            "ood_hard_k24": rk["loop_eval"]["ood_hard"]["24"]["safe_landing_rate"],
            "parallax_min_auroc": min(rk["physical_parallax"][s]["abort_score"]["auroc"] for s in ("id", "ood_med", "ood_hard")),
        },
        "sudoku": {
            "id_k64_on": sk["loop_eval"]["id"]["64"]["exact_board_acc"],
            "id_k64_off": sk["causal_ablation_k64"]["id"]["mem_off"],
            "ood_hard_d0_on": sk["loop_eval"]["ood_hard"]["64"]["exact_board_acc"],
            "ood_hard_d0_off": sk["causal_ablation_k64"]["ood_hard"]["mem_off"],
            "d0_off_minus_on_pp": round((sk["causal_ablation_k64"]["ood_hard"]["mem_off"] - sk["loop_eval"]["ood_hard"]["64"]["exact_board_acc"]) * 100.0, 2),
            "blind_d0_solved": sk["blind_v1_2_d0"]["dh_last_only"]["all_218"]["solved"],
            "blind_d0_dh_auroc": sk["blind_v1_2_d0"]["dh_last_only"]["all_218"]["auroc"],
            "blind_d0_surp_auroc": sk["blind_v1_2_d0"]["mem_surprise_only"]["all_218"]["auroc"],
            "armA_d4_ood_hard": m0["arm_a_ood_hard"]["D4"]["exact"],
            "armA_d3_v12_all_auroc": a3["all_218"]["auroc"],
            "armA_d3_v12_sng19_auroc": a3["singles_19"]["auroc"],
            "armA_d4_v12_solved": a4["all_218"]["solved"],
            "armA_d4_v12_win": a4["all_218"]["win_rate_half_ties"],
            "armA_d4_v12_all_auroc": a4["all_218"]["auroc"],
            "armA_d4_v12_sng19_auroc": a4["singles_19"]["auroc"],
            "armA_d4_fp": m0["blind_v1_2_arm_a"]["D4"]["imp_zero_energy_fp"],
            "armB_ood_hard": m0["arm_b_ood_hard"]["exact"],
            "armB_v12_solved": ab["all_218"]["solved"],
            "armB_v12_win": ab["all_218"]["win_rate_half_ties"],
            "armB_v12_all_auroc": ab["all_218"]["auroc"],
            "armB_v12_sng19_solved": ab["singles_19"]["solved"],
            "armB_v12_sng19_auroc": ab["singles_19"]["auroc"],
            "armB_fp": m0["blind_v1_2_arm_b"]["imp_zero_energy_fp"],
        },
    }


def agg(vals: list[float]) -> dict:
    a = np.array(vals, dtype=np.float64)
    return {"mean": round(float(a.mean()), 4), "std": round(float(a.std(ddof=1)), 4), "values": [round(float(v), 4) for v in vals]}


def main() -> None:
    t0 = time.perf_counter()
    sud_splits = load_or_build_sudoku_splits("runs/sudoku_splits_v1.npz")
    rk_splits = load_or_build_varlen_rocket_splits()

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

    r42 = load_seed42_record()
    r123 = run_one_seed(123, sud_splits, rk_splits, pairs, masks, sstrs, sarr)
    r777 = run_one_seed(777, sud_splits, rk_splits, pairs, masks, sstrs, sarr)
    all_runs = [r42, r123, r777]

    summary = {
        "stage1_f1": agg([r["stage1_f1"] for r in all_runs]),
        "rocket": {k: agg([r["rocket"][k] for r in all_runs]) for k in r42["rocket"]},
        "sudoku": {k: agg([r["sudoku"][k] for r in all_runs]) for k in r42["sudoku"]},
    }

    gates = {
        "gate1_energy_discovery_3seed": bool(all(r["stage1_f1"] >= 0.999 and r["stage1_fp"] == 0 for r in all_runs)),
        "gate2_rocket_3seed": bool(
            summary["rocket"]["ood_med_k16"]["mean"] >= 0.985
            and summary["rocket"]["ood_hard_k16_on"]["mean"] >= 0.92
            and summary["rocket"]["ood_hard_k24"]["mean"] >= 0.91
            and all(r["rocket"]["parallax_min_auroc"] >= 0.995 for r in all_runs)
        ),
        "gate3_sudoku_scaffold_3seed": bool(
            summary["sudoku"]["ood_hard_d0_off"]["mean"] >= 0.494
            and sum(1 for r in all_runs if r["sudoku"]["ood_hard_d0_off"] > r["sudoku"]["ood_hard_d0_on"]) >= 2
        ),
        "gate4_synergy_parallax_3seed": bool(
            summary["sudoku"]["armA_d4_v12_all_auroc"]["mean"] >= 0.975
            and summary["sudoku"]["armA_d4_v12_sng19_auroc"]["mean"] >= 0.970
            and all(r["sudoku"]["armA_d4_fp"] == 0 for r in all_runs)
        ),
    }
    gates["all_pass"] = all(gates.values())

    report = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-024",
        "hypothesis": "H-NANO-008",
        "total_sec": round(time.perf_counter() - t0, 1),
        "per_seed": {str(r["seed"]): r for r in all_runs},
        "summary_3seed": summary,
        "gates": gates,
    }
    out_p = pathlib.Path("runs/pre_nano_024_3seed_results.json")
    out_p.write_text(json.dumps(report, indent=2))

    print("\n==================== 3-SEED SUMMARY (42, 123, 777) ====================", flush=True)
    print(f"  Zero-Rule J_pos F1       : {summary['stage1_f1']['mean']*100:.4f}% +/- {summary['stage1_f1']['std']*100:.4f}% (FP=0 all 3)")
    print(f"  Rocket OOD-Med (K=16)    : {summary['rocket']['ood_med_k16']['mean']*100:.2f}% +/- {summary['rocket']['ood_med_k16']['std']*100:.2f}%")
    print(f"  Rocket OOD-Hard (K=16 ON): {summary['rocket']['ood_hard_k16_on']['mean']*100:.2f}% +/- {summary['rocket']['ood_hard_k16_on']['std']*100:.2f}%")
    print(f"  Rocket OOD-Hard (K=16 M0): {summary['rocket']['ood_hard_k16_off']['mean']*100:.2f}% +/- {summary['rocket']['ood_hard_k16_off']['std']*100:.2f}%")
    print(f"  Rocket OOD-Hard (K=24)   : {summary['rocket']['ood_hard_k24']['mean']*100:.2f}% +/- {summary['rocket']['ood_hard_k24']['std']*100:.2f}%")
    print(f"  Sudoku D0 OOD-Hard (M=ON): {summary['sudoku']['ood_hard_d0_on']['mean']*100:.2f}% +/- {summary['sudoku']['ood_hard_d0_on']['std']*100:.2f}%")
    print(f"  Sudoku D0 OOD-Hard (M=0) : {summary['sudoku']['ood_hard_d0_off']['mean']*100:.2f}% +/- {summary['sudoku']['ood_hard_d0_off']['std']*100:.2f}% (delta={summary['sudoku']['d0_off_minus_on_pp']['mean']:+.2f} +/- {summary['sudoku']['d0_off_minus_on_pp']['std']:.2f} pp)")
    print(f"  Sudoku D0 Blind dh AUROC : {summary['sudoku']['blind_d0_dh_auroc']['mean']:.4f} +/- {summary['sudoku']['blind_d0_dh_auroc']['std']:.4f}")
    print(f"  Sudoku D0 Blind Surp AU  : {summary['sudoku']['blind_d0_surp_auroc']['mean']:.4f} +/- {summary['sudoku']['blind_d0_surp_auroc']['std']:.4f}")
    print(f"  Arm A D4 OOD-Hard(500)   : {summary['sudoku']['armA_d4_ood_hard']['mean']*100:.2f}% +/- {summary['sudoku']['armA_d4_ood_hard']['std']*100:.2f}%")
    print(f"  Arm A D4 Blind All218 AU : {summary['sudoku']['armA_d4_v12_all_auroc']['mean']:.4f} +/- {summary['sudoku']['armA_d4_v12_all_auroc']['std']:.4f} (Sng19={summary['sudoku']['armA_d4_v12_sng19_auroc']['mean']:.4f} +/- {summary['sudoku']['armA_d4_v12_sng19_auroc']['std']:.4f})")
    print(f"  Arm B 64n OOD-Hard(500)  : {summary['sudoku']['armB_ood_hard']['mean']*100:.2f}% +/- {summary['sudoku']['armB_ood_hard']['std']*100:.2f}%")
    print(f"  Arm B 64n Blind All218 AU: {summary['sudoku']['armB_v12_all_auroc']['mean']:.4f} +/- {summary['sudoku']['armB_v12_all_auroc']['std']:.4f} (Sng19={summary['sudoku']['armB_v12_sng19_auroc']['mean']:.4f} +/- {summary['sudoku']['armB_v12_sng19_auroc']['std']:.4f})")
    print("GATES:", json.dumps(gates, indent=2), flush=True)


if __name__ == "__main__":
    main()

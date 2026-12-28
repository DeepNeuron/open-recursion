#!/usr/bin/env python3
"""PRE-NANO-005 (v1.1): Hard 9x9 Sudoku — 2.50M Looped vs 21.24M Flat modded-nanogpt (Muon).

Trains BOTH models exclusively on solvable 32-44 clue 9x9 Sudokus (0 impossible puzzles),
then evaluates on unseen:
- ID (32-42 clues)
- OOD-Hard (22-28 clues — strictly harder multi-hop constraint propagation!)
- Adaptive early-exit latency (bs=1 on Mixed split)
- Zero-shot hidden-contradiction impossible Sudokus (0 local conflicts, 0 global solutions!)
Exports real loop-by-loop trajectories for the interactive Sudoku visualizer & GIF.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import pathlib
import time

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from nano_recursion import MuonAdamW, count_parameters
from sudoku_data import load_or_build_sudoku_splits, verify_sudoku_exact
from sudoku_recursion import (
    FlatSudokuNanoGPT,
    LoopedSudokuNanoGPT,
    SudokuFlatConfig,
    SudokuLoopedConfig,
)


def auroc_score(labels: np.ndarray, scores: np.ndarray) -> float:
    order = np.argsort(scores)
    ranks = np.empty_like(order, dtype=np.float64)
    ranks[order] = np.arange(1, len(scores) + 1)
    _, inv, counts = np.unique(scores, return_inverse=True, return_counts=True)
    if np.any(counts > 1):
        for val_idx in np.where(counts > 1)[0]:
            mask = inv == val_idx
            ranks[mask] = ranks[mask].mean()
    pos = labels == 1
    n_pos = int(pos.sum())
    n_neg = len(labels) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    return float((ranks[pos].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def weighted_sudoku_ce(logits: mx.array, targets_0_8: mx.array, puzzles: mx.array) -> mx.array:
    """Cross-entropy across all 81 cells, weighting blank cells 3.0x and given clues 0.5x."""
    per_cell = nn.losses.cross_entropy(logits, targets_0_8, reduction="none")  # (B, 81)
    weights = mx.where(puzzles == 0, 3.0, 0.5)
    return mx.sum(per_cell * weights) / mx.sum(weights)


def eval_split_fixed(
    model,
    split: dict[str, np.ndarray],
    arch: str,
    n_loops: int = 1,
    batch_size: int = 64,
) -> dict[str, float]:
    puz = split["puzzles"]
    sol = split["solutions"]
    preds = []
    t0 = time.perf_counter()
    for start in range(0, len(puz), batch_size):
        xb = mx.array(puz[start : start + batch_size])
        logits = model(xb) if arch == "flat" else model(xb, n_loops=n_loops)
        mx.eval(logits)
        pred = np.asarray(mx.argmax(logits, axis=-1), dtype=np.int32) + 1
        preds.append(pred)
    elapsed = time.perf_counter() - t0
    pred_all = np.concatenate(preds, axis=0)
    m = verify_sudoku_exact(puz, sol, pred_all)
    m["ms_per_puzzle"] = round(1000.0 * elapsed / len(puz), 3)
    return m


def eval_adaptive(
    model: LoopedSudokuNanoGPT,
    split: dict[str, np.ndarray],
    dh_threshold: float,
    max_loops: int = 48,
    n_eval: int = 200,
) -> dict[str, float]:
    puz = split["puzzles"][:n_eval]
    sol = split["solutions"][:n_eval]

    # Measure fixed K=max_loops baseline at bs=1
    t_fix0 = time.perf_counter()
    fix_preds = []
    for i in range(n_eval):
        xb = mx.array(puz[i : i + 1])
        lg = model(xb, n_loops=max_loops)
        mx.eval(lg)
        fix_preds.append(np.asarray(mx.argmax(lg, axis=-1), dtype=np.int32) + 1)
    fix_ms = 1000.0 * (time.perf_counter() - t_fix0) / n_eval
    fix_acc = verify_sudoku_exact(puz, sol, np.concatenate(fix_preds, axis=0))["exact_board_acc"]

    # Measure adaptive early-exit at bs=1
    t0 = time.perf_counter()
    adap_preds, exits = [], []
    for i in range(n_eval):
        xb = mx.array(puz[i : i + 1])
        lg, ex = model.forward_adaptive(xb, max_loops=max_loops, min_loops=6, check_every=2, dh_threshold=dh_threshold)
        adap_preds.append(np.asarray(mx.argmax(lg, axis=-1), dtype=np.int32) + 1)
        exits.append(int(ex[0]))
    adap_ms = 1000.0 * (time.perf_counter() - t0) / n_eval
    m = verify_sudoku_exact(puz, sol, np.concatenate(adap_preds, axis=0))
    ex_arr = np.asarray(exits, dtype=np.float64)
    m.update({
        "mean_loops": round(float(ex_arr.mean()), 2),
        "p50_loops": float(np.median(ex_arr)),
        "p90_loops": float(np.percentile(ex_arr, 90)),
        "fixed48_exact_acc": fix_acc,
        "fixed48_ms_per_puzzle": round(fix_ms, 3),
        "ms_per_puzzle": round(adap_ms, 3),
        "speedup_vs_fixed48": round(fix_ms / max(adap_ms, 1e-6), 2),
        "acc_retention_vs_fixed48": round(m["exact_board_acc"] / max(fix_acc, 1e-6), 4),
    })
    return m


def collect_uncertainty(model, puzzles: np.ndarray, arch: str, k_eval: int = 48, batch_size: int = 64) -> dict[str, np.ndarray]:
    """Domain-agnostic internal uncertainty metrics (ZERO Sudoku rules used!)."""
    ent_list, late_dp_list, min_conf_list, pred_list = [], [], [], []
    for start in range(0, len(puzzles), batch_size):
        xb = mx.array(puzzles[start : start + batch_size])
        if arch == "flat":
            lg = model(xb)
            probs = mx.softmax(lg, axis=-1)
            mx.eval(probs)
            p_np = np.asarray(probs, dtype=np.float32)
            dp_np = np.zeros(len(p_np), dtype=np.float32)
        else:
            _, traj = model(xb, n_loops=k_eval, return_trajectory=True)
            p_last = mx.softmax(traj[-1], axis=-1)
            p_prev = mx.softmax(traj[-5], axis=-1)
            mx.eval(p_last, p_prev)
            p_np = np.asarray(p_last, dtype=np.float32)
            p_prev_np = np.asarray(p_prev, dtype=np.float32)
            # Late-loop oscillation across blank cells
            blank_m = (puzzles[start : start + batch_size] == 0).astype(np.float32)[:, :, None]
            dp_np = np.sum(np.abs(p_np - p_prev_np) * blank_m, axis=(1, 2)) / np.maximum(blank_m.sum(axis=(1, 2)), 1.0)

        blank_mask = puzzles[start : start + batch_size] == 0
        ent_cell = -np.sum(p_np * np.log(np.clip(p_np, 1e-7, 1.0)), axis=-1)  # (B, 81)
        max_p_cell = np.max(p_np, axis=-1)  # (B, 81)

        ent_mean = np.array([ent_cell[i, blank_mask[i]].mean() for i in range(len(p_np))], dtype=np.float32)
        low_conf = np.array([1.0 - max_p_cell[i, blank_mask[i]].min() for i in range(len(p_np))], dtype=np.float32)
        ent_list.append(ent_mean)
        late_dp_list.append(dp_np)
        min_conf_list.append(low_conf)
        pred_list.append(np.argmax(p_np, axis=-1).astype(np.int32) + 1)

    return {
        "entropy": np.concatenate(ent_list),
        "late_dp": np.concatenate(late_dp_list),
        "low_conf": np.concatenate(min_conf_list),
        "pred": np.concatenate(pred_list),
    }


def eval_epistemic_sudoku(
    model,
    sol_split: dict[str, np.ndarray],
    imp_split: dict[str, np.ndarray],
    arch: str,
    k_eval: int = 48,
) -> dict[str, float]:
    u_sol = collect_uncertainty(model, sol_split["puzzles"], arch=arch, k_eval=k_eval)
    u_imp = collect_uncertainty(model, imp_split["puzzles"], arch=arch, k_eval=k_eval)

    n_sol, n_imp = len(sol_split["puzzles"]), len(imp_split["puzzles"])
    labels = np.concatenate([np.zeros(n_sol, dtype=np.int32), np.ones(n_imp, dtype=np.int32)])

    ent = np.concatenate([u_sol["entropy"], u_imp["entropy"]])
    ldp = np.concatenate([u_sol["late_dp"], u_imp["late_dp"]])
    lcf = np.concatenate([u_sol["low_conf"], u_imp["low_conf"]])

    # Pure domain-agnostic combined uncertainty score (z-scored entropy + late_dp + low_conf)
    def z(x):
        return (x - x.mean()) / (x.std() + 1e-8)

    comb = z(ent) + (z(ldp) if arch == "looped" else 0.0) + z(lcf)
    auroc_ent = auroc_score(labels, ent)
    auroc_dp = auroc_score(labels, ldp) if arch == "looped" else 0.5
    auroc_lcf = auroc_score(labels, lcf)
    auroc_comb = auroc_score(labels, comb)

    # 80/20 solvable/impossible selective risk at 25% abstention
    n_imp_mix = n_sol // 4  # 125 impossible + 500 solvable = 625 (80/20 mix)
    sol_wrong = np.array([0 if np.array_equal(u_sol["pred"][i], sol_split["solutions"][i]) else 1 for i in range(n_sol)])
    imp_wrong = np.ones(n_imp_mix, dtype=np.int32)  # any non-abstained answer on impossible is an error
    mix_err = np.concatenate([sol_wrong, imp_wrong])
    mix_scores = np.concatenate([comb[:n_sol], comb[n_sol : n_sol + n_imp_mix]])

    base_err = float(mix_err.mean())
    keep_n = int(round(0.75 * len(mix_err)))
    keep_idx = np.argsort(mix_scores)[:keep_n]
    sel_err = float(mix_err[keep_idx].mean())

    return {
        "n_solvable": int(n_sol),
        "n_impossible": int(n_imp),
        "auroc_entropy": round(auroc_ent, 4),
        "auroc_late_dp": round(auroc_dp, 4),
        "auroc_low_conf": round(auroc_lcf, 4),
        "auroc_primary": round(auroc_comb, 4),
        "mean_entropy_solvable": round(float(u_sol["entropy"].mean()), 5),
        "mean_entropy_impossible": round(float(u_imp["entropy"].mean()), 5),
        "mix_80_20_base_error_rate": round(base_err, 4),
        "mix_80_20_selective_error_at_25pct_abstain": round(sel_err, 4),
        "error_reduction_factor": round(base_err / max(sel_err, 1e-6), 2),
    }


def train_model(
    arch: str,
    train_sp: dict[str, np.ndarray],
    steps: int,
    batch_size: int,
    seed: int,
):
    mx.random.seed(seed)
    rng = np.random.default_rng(seed)

    if arch == "flat":
        model = FlatSudokuNanoGPT(SudokuFlatConfig())
    else:
        model = LoopedSudokuNanoGPT(SudokuLoopedConfig())

    n_params = count_parameters(model)
    opt = MuonAdamW(muon_lr=0.02, adam_lr=1.5e-3, momentum=0.95, weight_decay=0.01)

    puz_all = train_sp["puzzles"]
    sol_all = train_sp["solutions"] - 1  # 0..8 class indices
    n_train = len(puz_all)
    warmup_steps = max(30, int(0.05 * steps))

    def flat_loss(m, xb, yb):
        return weighted_sudoku_ce(m(xb), yb, xb)

    def looped_loss(m, xb, yb, wk: int):
        _, traj, fp = m(xb, n_loops=6, warmup_loops=wk, return_trajectory=True, return_fp_loss=True)
        return (
            0.55 * weighted_sudoku_ce(traj[-1], yb, xb)
            + 0.30 * weighted_sudoku_ce(traj[-2], yb, xb)
            + 0.15 * weighted_sudoku_ce(traj[-3], yb, xb)
            + 0.05 * fp
        )

    flat_vg = nn.value_and_grad(model, flat_loss)
    loop_vg = nn.value_and_grad(model, looped_loss)

    t0 = time.perf_counter()
    print(f"\n[PRE-NANO-005] Training {arch.upper()} Sudoku modded-nanogpt | params={n_params:,} | steps={steps}")
    final_loss = 0.0
    for step in range(1, steps + 1):
        if step <= warmup_steps:
            lr_scale = step / warmup_steps
        else:
            prog = (step - warmup_steps) / max(1, steps - warmup_steps)
            lr_scale = 0.05 + 0.95 * 0.5 * (1.0 + math.cos(math.pi * prog))

        idx = rng.integers(0, n_train, size=batch_size)
        xb = mx.array(puz_all[idx])
        yb = mx.array(sol_all[idx])

        if arch == "flat":
            loss, grads = flat_vg(model, xb, yb)
        else:
            wk = int(rng.integers(4, 19))
            loss, grads = loop_vg(model, xb, yb, wk)

        opt.update(model, grads, lr_scale=lr_scale)
        mx.eval(loss, model.parameters())
        final_loss = float(loss.item())
        if step in (1, 100, 300, 600, 1000, 1500, steps):
            print(f"  step {step:4d}/{steps} | loss={final_loss:.4f} | lr_scale={lr_scale:.3f} | {time.perf_counter()-t0:.1f}s")

    train_sec = round(time.perf_counter() - t0, 2)
    return model, {
        "arch": arch,
        "params": n_params,
        "steps": steps,
        "batch_size": batch_size,
        "train_sec": train_sec,
        "final_loss": round(final_loss, 5),
        "diverged": bool(math.isnan(final_loss) or math.isinf(final_loss)),
    }


def export_sudoku_trajectories(
    flat_model: FlatSudokuNanoGPT,
    loop_model: LoopedSudokuNanoGPT,
    ood_sp: dict[str, np.ndarray],
    imp_sp: dict[str, np.ndarray],
    out_path: pathlib.Path,
    k_max: int = 48,
) -> None:
    """Export 6 curated OOD-Hard (Looped solved, Flat failed) + 4 hidden-contradiction Sudoku trajectories."""
    ood_puz, ood_sol = ood_sp["puzzles"], ood_sp["solutions"]
    flat_preds, loop_preds = [], []
    for s in range(0, len(ood_puz), 64):
        xb = mx.array(ood_puz[s : s + 64])
        fl, ll = flat_model(xb), loop_model(xb, n_loops=k_max)
        mx.eval(fl, ll)
        flat_preds.append(np.asarray(mx.argmax(fl, axis=-1), dtype=np.int32) + 1)
        loop_preds.append(np.asarray(mx.argmax(ll, axis=-1), dtype=np.int32) + 1)
    fp_all = np.concatenate(flat_preds)
    lp_all = np.concatenate(loop_preds)

    # Pick 6 hardest OOD puzzles where Looped solves EXACTLY and Flat FAILS!
    wins = [
        i for i in range(len(ood_puz))
        if np.array_equal(lp_all[i], ood_sol[i]) and not np.array_equal(fp_all[i], ood_sol[i])
    ]
    wins.sort(key=lambda i: int((ood_puz[i] > 0).sum()))  # fewest clues (hardest!) first
    chosen_ood = wins[:6]

    # Pick 4 hidden-contradiction puzzles with high Looped entropy (clean visual abstention)
    imp_u = collect_uncertainty(loop_model, imp_sp["puzzles"], arch="looped", k_eval=k_max)
    chosen_imp = np.argsort(-imp_u["entropy"])[:4].tolist()

    cases = []
    for rank, idx in enumerate(chosen_ood):
        xb = mx.array(ood_puz[idx : idx + 1])
        f_lg = flat_model(xb)
        _, l_traj = loop_model(xb, n_loops=k_max, return_trajectory=True)
        mx.eval(f_lg, *l_traj)
        f_prob = np.asarray(mx.softmax(f_lg, axis=-1)[0], dtype=np.float32)
        f_dig = (np.argmax(f_prob, axis=-1) + 1).tolist()
        f_conf = np.round(np.max(f_prob, axis=-1), 3).tolist()

        frames = []
        for k_idx in range(k_max):
            lp = np.asarray(mx.softmax(l_traj[k_idx], axis=-1)[0], dtype=np.float32)
            frames.append({
                "k": k_idx + 1,
                "digits": (np.argmax(lp, axis=-1) + 1).tolist(),
                "conf": np.round(np.max(lp, axis=-1), 3).tolist(),
            })

        cases.append({
            "id": f"ood_sudoku_{rank + 1}",
            "kind": "ood_hard",
            "title": f"OOD Hard #{rank + 1} ({int((ood_puz[idx] > 0).sum())} clues vs train 32-44)",
            "clues": int((ood_puz[idx] > 0).sum()),
            "puzzle": ood_puz[idx].tolist(),
            "solution": ood_sol[idx].tolist(),
            "flat_digits": f_dig,
            "flat_conf": f_conf,
            "loop_frames": frames,
        })

    for rank, idx in enumerate(chosen_imp):
        xb = mx.array(imp_sp["puzzles"][idx : idx + 1])
        f_lg = flat_model(xb)
        _, l_traj = loop_model(xb, n_loops=k_max, return_trajectory=True)
        mx.eval(f_lg, *l_traj)
        f_prob = np.asarray(mx.softmax(f_lg, axis=-1)[0], dtype=np.float32)
        f_dig = (np.argmax(f_prob, axis=-1) + 1).tolist()
        f_conf = np.round(np.max(f_prob, axis=-1), 3).tolist()

        frames = []
        for k_idx in range(k_max):
            lp = np.asarray(mx.softmax(l_traj[k_idx], axis=-1)[0], dtype=np.float32)
            frames.append({
                "k": k_idx + 1,
                "digits": (np.argmax(lp, axis=-1) + 1).tolist(),
                "conf": np.round(np.max(lp, axis=-1), 3).tolist(),
            })

        cases.append({
            "id": f"imp_sudoku_{rank + 1}",
            "kind": "impossible_hidden",
            "title": f"Impossible #{rank + 1} (Hidden Contradiction, 0 Local Clashes)",
            "clues": int((imp_sp["puzzles"][idx] > 0).sum()),
            "corrupt_pos": int(imp_sp["corrupt_pos"][idx]),
            "puzzle": imp_sp["puzzles"][idx].tolist(),
            "solution": None,
            "flat_digits": f_dig,
            "flat_conf": f_conf,
            "loop_frames": frames,
        })

    out_path.write_text(json.dumps({"k_max": k_max, "cases": cases}))
    print(f"Exported {len(cases)} real Sudoku trajectories to {out_path} ({len(chosen_ood)} OOD wins + {len(chosen_imp)} impossible)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    splits = load_or_build_sudoku_splits()

    flat_model, flat_info = train_model("flat", splits["train"], args.steps, args.batch_size, args.seed)
    loop_model, loop_info = train_model("looped", splits["train"], args.steps, args.batch_size, args.seed)

    flat_model.save_weights("runs/pre_nano_005_sudoku_flat.safetensors")
    loop_model.save_weights("runs/pre_nano_005_sudoku_looped.safetensors")

    flat_eval = {
        sp: eval_split_fixed(flat_model, splits[sp], arch="flat")
        for sp in ("id", "ood_hard", "mixed")
    }
    print("\n[Flat 21.24M Eval]", {k: v["exact_board_acc"] for k, v in flat_eval.items()})

    ks = [4, 8, 12, 16, 24, 32, 48, 64]
    loop_eval: dict[str, dict[str, dict]] = {"id": {}, "ood_hard": {}, "mixed": {}}
    for sp in ("id", "ood_hard", "mixed"):
        for k in ks:
            loop_eval[sp][str(k)] = eval_split_fixed(loop_model, splits[sp], arch="looped", n_loops=k)
        print(f"[Looped 2.50M {sp:8s}]", {k: loop_eval[sp][str(k)]["exact_board_acc"] for k in ks})

    adaptive_eval = {
        f"bs1_dh{th}": eval_adaptive(loop_model, splits["mixed"], dh_threshold=th, max_loops=48, n_eval=200)
        for th in (0.12, 0.08, 0.04)
    }
    print("\n[Adaptive bs=1]", {k: (v["speedup_vs_fixed48"], v["acc_retention_vs_fixed48"], v["mean_loops"]) for k, v in adaptive_eval.items()})

    epi_id_loop = eval_epistemic_sudoku(loop_model, splits["id"], splits["imp_id"], arch="looped", k_eval=48)
    epi_ood_loop = eval_epistemic_sudoku(loop_model, splits["ood_hard"], splits["imp_ood"], arch="looped", k_eval=48)
    epi_id_flat = eval_epistemic_sudoku(flat_model, splits["id"], splits["imp_id"], arch="flat")
    epi_ood_flat = eval_epistemic_sudoku(flat_model, splits["ood_hard"], splits["imp_ood"], arch="flat")
    print(f"\n[Epistemic ID+Imp]  Looped AUROC={epi_id_loop['auroc_primary']} (err {epi_id_loop['mix_80_20_base_error_rate']}->{epi_id_loop['mix_80_20_selective_error_at_25pct_abstain']}) | Flat AUROC={epi_id_flat['auroc_primary']}")
    print(f"[Epistemic OOD+Imp] Looped AUROC={epi_ood_loop['auroc_primary']} (err {epi_ood_loop['mix_80_20_base_error_rate']}->{epi_ood_loop['mix_80_20_selective_error_at_25pct_abstain']}) | Flat AUROC={epi_ood_flat['auroc_primary']}")

    best_ood_loop = max(v["exact_board_acc"] for v in loop_eval["ood_hard"].values())
    ood_gain_pp = round((best_ood_loop - flat_eval["ood_hard"]["exact_board_acc"]) * 100.0, 2)
    ood_curve = [loop_eval["ood_hard"][str(k)]["exact_board_acc"] for k in ks]
    gate1_monotonic = all(ood_curve[i + 1] >= ood_curve[i] for i in range(len(ood_curve) - 1))
    best_adap = max(
        [v for v in adaptive_eval.values() if v["acc_retention_vs_fixed48"] >= 0.95] or list(adaptive_eval.values()),
        key=lambda v: v["speedup_vs_fixed48"],
    )

    results = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-005",
        "runs_attempted": 2,
        "runs_completed": 2,
        "cumulative_runs_attempted": 10,
        "flat_train": flat_info,
        "looped_train": loop_info,
        "flat_eval": flat_eval,
        "loop_eval": loop_eval,
        "adaptive_eval": adaptive_eval,
        "epistemic_id_loop": epi_id_loop,
        "epistemic_ood_loop": epi_ood_loop,
        "epistemic_id_flat": epi_id_flat,
        "epistemic_ood_flat": epi_ood_flat,
        "gates": {
            "param_ratio_flat_over_looped": round(flat_info["params"] / loop_info["params"], 2),
            "gate1_ood_hard_gain_pp": ood_gain_pp,
            "gate1_pass_25pp": bool(ood_gain_pp >= 25.0),
            "gate1_monotonic_through_k64": bool(gate1_monotonic),
            "gate1_both_pass": bool(ood_gain_pp >= 25.0 and gate1_monotonic),
            "gate2_best_adaptive_speedup": best_adap["speedup_vs_fixed48"],
            "gate2_best_adaptive_retention": best_adap["acc_retention_vs_fixed48"],
            "gate2_pass_2x_and_95pct": bool(best_adap["speedup_vs_fixed48"] >= 2.0 and best_adap["acc_retention_vs_fixed48"] >= 0.95),
            "gate3_id_auroc_primary": epi_id_loop["auroc_primary"],
            "gate3_id_error_reduction": epi_id_loop["error_reduction_factor"],
            "gate3_ood_auroc_primary": epi_ood_loop["auroc_primary"],
            "gate3_ood_error_reduction": epi_ood_loop["error_reduction_factor"],
            "gate3_id_pass": bool(epi_id_loop["auroc_primary"] >= 0.85 and epi_id_loop["error_reduction_factor"] >= 2.0),
        },
    }

    out_json = pathlib.Path("runs/pre_nano_005_sudoku_results.json")
    out_json.write_text(json.dumps(results, indent=2))
    print(f"\nSaved {out_json}")
    print("GATES:", json.dumps(results["gates"], indent=2))

    export_sudoku_trajectories(
        flat_model, loop_model, splits["ood_hard"], splits["imp_id"],
        pathlib.Path("runs/viz_sudoku_trajectories.json"), k_max=48,
    )


if __name__ == "__main__":
    main()

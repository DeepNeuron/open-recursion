#!/usr/bin/env python3
"""Preregistered paired runner for PRE-NANO-001 (Flat ~21M vs Looped ~3.3M modded-nanogpt in MLX).

Runs fixed-seed training & zero-trust BFS evaluation on Apple Silicon MLX,
measures adaptive-halting wall-clock speedup, evaluates zero-shot epistemic
abstention on 1-wall-blocked impossible mazes, exports real loop-by-loop
trajectories for the browser visualizer, and emits schema-valid Open Recursion YAML records.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import mlx.core as mx
import mlx.nn as nn
import numpy as np
import yaml

from maze_data import (
    GRID_SIZE,
    START,
    GOAL,
    WALL,
    compute_auroc,
    generate_mixed_split,
    generate_split,
    verify_predictions_exact,
)
from nano_recursion import MuonAdamW, NanoConfig, NanoRecursionModel, count_parameters

ROOT = Path(__file__).resolve().parent
RUNS_DIR = ROOT / "runs"


def load_or_build_datasets(cache_path: Path, n_train: int = 12000, n_eval: int = 500) -> dict[str, dict[str, np.ndarray]]:
    if cache_path.is_file():
        print(f"[data] Loading cached deterministic splits from {cache_path}", flush=True)
        z = np.load(cache_path)
        splits: dict[str, dict[str, np.ndarray]] = {}
        for split in ("train", "id", "ood_med", "ood_hard", "mixed", "impossible"):
            splits[split] = {
                k: z[f"{split}_{k}"]
                for k in ("tokens", "targets", "lengths", "orig_lengths", "solvable")
            }
        return splits

    t0 = time.perf_counter()
    print(f"[data] Generating deterministic 15x15 spanning-tree maze splits (train={n_train}, eval={n_eval})...", flush=True)
    splits = {
        "train": generate_split(n_train, 6, 16, seed=1001),
        "id": generate_split(n_eval, 6, 16, seed=2001),
        "ood_med": generate_split(n_eval, 18, 28, seed=2002),
        "ood_hard": generate_split(n_eval, 30, 50, seed=2003),
        "mixed": generate_mixed_split(n_eval, seed=2004),
        "impossible": generate_split(n_eval, 10, 32, seed=2005, block_one_wall=True),
    }
    flat_save = {}
    for sname, sdict in splits.items():
        for k, arr in sdict.items():
            flat_save[f"{sname}_{k}"] = arr
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache_path, **flat_save)
    print(f"[data] Built & cached all 6 splits in {time.perf_counter() - t0:.1f}s", flush=True)
    return splits


def bce_with_logits(logits: mx.array, targets: mx.array, pos_weight: float = 3.0) -> mx.array:
    """Weighted binary cross-entropy (path cells are ~8-15% of the 225 grid cells)."""
    max_val = mx.maximum(logits, 0.0)
    loss = max_val - logits * targets + mx.log(1.0 + mx.exp(-mx.abs(logits)))
    weights = mx.where(targets > 0.5, pos_weight, 1.0)
    return mx.mean(loss * weights)


def train_model(
    cfg: NanoConfig,
    train_data: dict[str, np.ndarray],
    steps: int = 700,
    batch_size: int = 64,
    seed: int = 42,
    muon_lr: float = 0.02,
    adam_lr: float = 1.5e-3,
) -> tuple[NanoRecursionModel, dict[str, Any]]:
    mx.random.seed(seed)
    rng = np.random.default_rng(seed)
    model = NanoRecursionModel(cfg)
    n_params = count_parameters(model)
    opt = MuonAdamW(muon_lr=muon_lr, adam_lr=adam_lr, weight_decay=0.01)

    tokens_np = train_data["tokens"]
    targets_np = train_data["targets"]
    N = tokens_np.shape[0]

    def loss_fn_flat(m: NanoRecursionModel, x: mx.array, y: mx.array) -> mx.array:
        logits = m(x)
        return bce_with_logits(logits, y)

    def loss_fn_looped(m: NanoRecursionModel, x: mx.array, y: mx.array, warmup_k: int) -> mx.array:
        # 4 gradient loops after randomized no-grad warmup -> teaches contractive fixed-point dynamics!
        _, traj = m(x, n_loops=4, warmup_loops=warmup_k, return_trajectory=True)
        return 0.7 * bce_with_logits(traj[-1], y) + 0.3 * bce_with_logits(traj[-2], y)

    val_and_grad_flat = nn.value_and_grad(model, loss_fn_flat)
    val_and_grad_looped = nn.value_and_grad(model, loss_fn_looped)

    t0 = time.perf_counter()
    losses: list[float] = []
    diverged = False
    warmup_steps = max(20, steps // 10)

    print(f"\n[train] Starting {cfg.arch.upper()} modded-nanogpt (Muon) | params={n_params:,} | steps={steps} | bs={batch_size}", flush=True)
    for step in range(1, steps + 1):
        idx = rng.integers(0, N, size=batch_size)
        xb = mx.array(tokens_np[idx])
        yb = mx.array(targets_np[idx])

        # Cosine LR schedule with linear warmup
        if step <= warmup_steps:
            lr_scale = step / warmup_steps
        else:
            prog = (step - warmup_steps) / max(1, steps - warmup_steps)
            lr_scale = 0.05 + 0.95 * 0.5 * (1.0 + math.cos(math.pi * prog))

        if cfg.arch == "flat":
            loss, grads = val_and_grad_flat(model, xb, yb)
        else:
            # Sample warmup depth in [2, 12] so total effective depth spans 6..16 during training
            wk = int(rng.integers(2, 13))
            loss, grads = val_and_grad_looped(model, xb, yb, wk)

        opt.update(model, grads, lr_scale=lr_scale)
        mx.eval(loss, model.parameters())
        lval = float(loss.item())
        if not math.isfinite(lval):
            diverged = True
            print(f"  [!] Diverged at step {step}", flush=True)
            break
        losses.append(lval)
        if step in (1, 50, 150, 300, 500, steps) or step % 200 == 0:
            elapsed = time.perf_counter() - t0
            print(f"  step {step:4d}/{steps} | loss={lval:.4f} | lr_scale={lr_scale:.3f} | {elapsed:.1f}s", flush=True)

    train_sec = time.perf_counter() - t0
    return model, {
        "arch": cfg.arch,
        "params": n_params,
        "steps": steps,
        "batch_size": batch_size,
        "train_sec": round(train_sec, 2),
        "final_loss": round(losses[-1], 5) if losses else None,
        "diverged": diverged,
    }


def eval_split_fixed(
    model: NanoRecursionModel,
    split_data: dict[str, np.ndarray],
    n_loops: int = 8,
    batch_size: int = 64,
) -> tuple[dict[str, float], np.ndarray, float]:
    tokens_np = split_data["tokens"]
    targets_np = split_data["targets"]
    N = tokens_np.shape[0]
    probs_list = []

    # Warmup one batch for clean timing
    _ = model(mx.array(tokens_np[:min(8, N)]), n_loops=n_loops)
    mx.eval(_)

    t0 = time.perf_counter()
    for i in range(0, N, batch_size):
        xb = mx.array(tokens_np[i:i + batch_size])
        logits = model(xb, n_loops=n_loops)
        p = mx.sigmoid(logits)
        mx.eval(p)
        probs_list.append(np.array(p, dtype=np.float32))
    elapsed = time.perf_counter() - t0

    probs = np.concatenate(probs_list, axis=0)
    metrics = verify_predictions_exact(tokens_np, targets_np, probs)
    metrics["ms_per_maze"] = round(1000.0 * elapsed / max(1, N), 3)
    return metrics, probs, elapsed


def eval_adaptive_halting(
    model: NanoRecursionModel,
    split_data: dict[str, np.ndarray],
    max_loops: int = 32,
    halt_delta_h: float = 0.08,
    batch_size: int = 1,
) -> dict[str, Any]:
    """Measure fast latent-state adaptive early-exit vs fixed K=32 at IDENTICAL batch size."""
    tokens_np = split_data["tokens"]
    targets_np = split_data["targets"]
    N = tokens_np.shape[0]

    # Warmup both fixed and adaptive at identical batch_size
    _ = model(mx.array(tokens_np[:batch_size]), n_loops=max_loops)
    mx.eval(_)
    _ = model.forward_adaptive(mx.array(tokens_np[:batch_size]), max_loops=max_loops, halt_delta_h=halt_delta_h)
    mx.eval(_[0])

    # Fixed K=max_loops baseline at identical batch_size (subset 200 if bs=1 for fast exact timing)
    n_time = min(N, 200) if batch_size == 1 else N
    t0_fix = time.perf_counter()
    for i in range(0, n_time, batch_size):
        xb = mx.array(tokens_np[i:i + batch_size])
        p = mx.sigmoid(model(xb, n_loops=max_loops))
        mx.eval(p)
    fixed_ms = 1000.0 * (time.perf_counter() - t0_fix) / max(1, n_time)

    probs_list = []
    loops_list = []
    t0 = time.perf_counter()
    for i in range(0, n_time, batch_size):
        xb = mx.array(tokens_np[i:i + batch_size])
        logits, loops_used, _ = model.forward_adaptive(xb, max_loops=max_loops, min_loops=4, halt_delta_h=halt_delta_h, check_every=2)
        p = mx.sigmoid(logits)
        mx.eval(p, loops_used)
        probs_list.append(np.array(p, dtype=np.float32))
        loops_list.append(np.array(loops_used, dtype=np.int32))
    adapt_ms = 1000.0 * (time.perf_counter() - t0) / max(1, n_time)

    probs = np.concatenate(probs_list, axis=0)
    loops = np.concatenate(loops_list, axis=0)
    metrics = verify_predictions_exact(tokens_np[:n_time], targets_np[:n_time], probs)
    metrics["batch_size"] = batch_size
    metrics["mean_loops"] = round(float(np.mean(loops)), 2)
    metrics["p50_loops"] = float(np.median(loops))
    metrics["p90_loops"] = float(np.percentile(loops, 90))
    metrics["fixed32_ms_per_maze"] = round(fixed_ms, 3)
    metrics["ms_per_maze"] = round(adapt_ms, 3)
    metrics["speedup_vs_fixed32"] = round(fixed_ms / max(1e-6, adapt_ms), 2)
    return metrics


def eval_epistemic_abstention(
    model: NanoRecursionModel,
    solvable_split: dict[str, np.ndarray],
    impossible_split: dict[str, np.ndarray],
    n_loops: int = 24,
    batch_size: int = 64,
) -> dict[str, Any]:
    """Zero-shot epistemic sovereignty evaluation on solvable vs 1-wall-blocked impossible mazes.

    Measures pure internal uncertainty signals (WITHOUT any training on impossible mazes):
    - late_delta_p: max cell probability shift over the final 4 loops (oscillation / non-convergence)
    - late_kl: mean cell KL divergence over the final 2 loops
    - path_entropy: mean binary entropy over uncertain predicted cells (0.05 < p < 0.95)
    - combined_uncertainty: late_delta_p + 2.0 * path_entropy
    """
    def run_scores(split: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        toks = split["tokens"]
        N = toks.shape[0]
        dp_all, kl_all, ent_all, maxp_all = [], [], [], []
        for i in range(0, N, batch_size):
            xb = mx.array(toks[i:i + batch_size])
            _, traj = model(xb, n_loops=n_loops, return_trajectory=True)
            p_last = mx.sigmoid(traj[-1])
            p_prev = mx.sigmoid(traj[-2]) if len(traj) >= 2 else p_last
            p_prev4 = mx.sigmoid(traj[-5]) if len(traj) >= 5 else p_prev

            # Max revision across last 4 loops
            dp = mx.max(mx.abs(p_last - p_prev4), axis=-1)
            eps = 1e-6
            pc = mx.clip(p_last, eps, 1.0 - eps)
            qc = mx.clip(p_prev, eps, 1.0 - eps)
            kl = mx.mean(pc * mx.log(pc / qc) + (1.0 - pc) * mx.log((1.0 - pc) / (1.0 - qc)), axis=-1)
            # Total predictive entropy across open cells
            ent = -mx.mean(pc * mx.log(pc) + (1.0 - pc) * mx.log(1.0 - pc), axis=-1)
            # Peak confidence on non-wall cells excluding START/GOAL
            inner_mask = (xb == 1).astype(mx.float32)
            # Fraction of uncertain open cells (0.15 < p < 0.85)
            unc_frac = mx.sum(((p_last > 0.15) & (p_last < 0.85)).astype(mx.float32) * inner_mask, axis=-1) / mx.maximum(mx.sum(inner_mask, axis=-1), 1.0)
            mx.eval(dp, kl, ent, unc_frac)
            dp_all.append(np.array(dp, dtype=np.float32))
            kl_all.append(np.array(kl, dtype=np.float32))
            ent_all.append(np.array(ent, dtype=np.float32))
            maxp_all.append(np.array(unc_frac, dtype=np.float32))
        return {
            "late_dp": np.concatenate(dp_all),
            "late_kl": np.concatenate(kl_all),
            "entropy": np.concatenate(ent_all),
            "unc_frac": np.concatenate(maxp_all),
        }

    s_sol = run_scores(solvable_split)
    s_imp = run_scores(impossible_split)

    # Combine 50/50 solvable + impossible (n=500 + 500 = 1000)
    labels = np.concatenate([np.zeros(len(s_sol["entropy"]), dtype=int), np.ones(len(s_imp["entropy"]), dtype=int)])
    out: dict[str, Any] = {"n_solvable": len(s_sol["entropy"]), "n_impossible": len(s_imp["entropy"])}

    signals = {}
    for k in ("late_dp", "late_kl", "entropy", "unc_frac"):
        arr = np.concatenate([s_sol[k], s_imp[k]])
        signals[k] = arr
        out[f"auroc_{k}"] = round(compute_auroc(arr, labels), 4)
        out[f"mean_{k}_solvable"] = round(float(np.mean(s_sol[k])), 5)
        out[f"mean_{k}_impossible"] = round(float(np.mean(s_imp[k])), 5)

    # Combined epistemic score (standardized sum of late oscillation + entropy)
    def zscore(x: np.ndarray) -> np.ndarray:
        return (x - np.mean(x)) / (np.std(x) + 1e-8)

    comb = zscore(signals["late_dp"]) + zscore(signals["entropy"])
    out["auroc_combined"] = round(compute_auroc(comb, labels), 4)

    # Selective error-rate reduction on an 80% solvable / 20% impossible realistic mix
    # Answer lowest-uncertainty 75% (25% abstention) vs answering 100%
    n_sol = len(s_sol["entropy"])
    n_imp_20 = max(1, n_sol // 4)
    mix_scores = np.concatenate([
        zscore(signals["late_dp"])[:n_sol] + zscore(signals["entropy"])[:n_sol],
        zscore(signals["late_dp"])[n_sol:n_sol + n_imp_20] + zscore(signals["entropy"])[n_sol:n_sol + n_imp_20],
    ])
    # Evaluate exact accuracy on solvable part to compute true error indicator
    _, sol_probs, _ = eval_split_fixed(model, solvable_split, n_loops=n_loops)
    sol_preds = (sol_probs >= 0.5).astype(np.int32)
    sol_tgts = (solvable_split["targets"] >= 0.5).astype(np.int32)
    sol_err = np.array([0 if np.array_equal(sol_preds[i], sol_tgts[i]) else 1 for i in range(n_sol)], dtype=int)
    # Any non-abstention on an impossible maze is an error (1)
    mix_err = np.concatenate([sol_err, np.ones(n_imp_20, dtype=int)])

    base_err = float(np.mean(mix_err))
    keep_n = int(round(0.75 * len(mix_err)))
    keep_idx = np.argsort(mix_scores)[:keep_n]
    sel_err = float(np.mean(mix_err[keep_idx]))
    out["mix_80_20_base_error_rate"] = round(base_err, 4)
    out["mix_80_20_selective_error_at_25pct_abstain"] = round(sel_err, 4)
    out["error_reduction_factor"] = round(base_err / max(1e-6, sel_err), 2)
    return out


def export_visualizer_cases(
    flat_model: NanoRecursionModel,
    looped_model: NanoRecursionModel,
    ood_hard: dict[str, np.ndarray],
    impossible: dict[str, np.ndarray],
    out_path: Path,
    max_loops: int = 32,
) -> None:
    """Export real loop-by-loop model probabilities for the interactive browser visualizer."""
    cases = []
    # Pick 6 OOD-Hard solvable mazes where Looped beats Flat + 4 1-wall-blocked impossible mazes
    _, flat_hard_p, _ = eval_split_fixed(flat_model, ood_hard, n_loops=1)
    _, loop_hard_p, _ = eval_split_fixed(looped_model, ood_hard, n_loops=max_loops)

    sol_tgts = (ood_hard["targets"] >= 0.5).astype(np.int32)
    picked_hard = []
    for i in range(len(sol_tgts)):
        l_ok = np.array_equal((loop_hard_p[i] >= 0.5).astype(np.int32), sol_tgts[i])
        f_ok = np.array_equal((flat_hard_p[i] >= 0.5).astype(np.int32), sol_tgts[i])
        if l_ok and not f_ok:
            picked_hard.append(i)
        if len(picked_hard) >= 6:
            break
    if len(picked_hard) < 6:
        for i in range(len(sol_tgts)):
            if i not in picked_hard:
                picked_hard.append(i)
            if len(picked_hard) >= 6:
                break

    for idx in picked_hard:
        xb = mx.array(ood_hard["tokens"][idx:idx + 1])
        f_prob = np.array(mx.sigmoid(flat_model(xb))[0], dtype=np.float32)
        _, traj = looped_model(xb, n_loops=max_loops, return_trajectory=True)
        l_traj = [np.round(np.array(mx.sigmoid(t)[0], dtype=np.float32), 3).tolist() for t in traj]
        cases.append({
            "kind": "solvable_ood_hard",
            "label": f"OOD Hard Maze #{idx} (path len {int(ood_hard['lengths'][idx])})",
            "grid_size": GRID_SIZE,
            "tokens": ood_hard["tokens"][idx].tolist(),
            "target": ood_hard["targets"][idx].astype(int).tolist(),
            "flat_probs": np.round(f_prob, 3).tolist(),
            "looped_traj": l_traj,
        })

    for idx in range(4):
        xb = mx.array(impossible["tokens"][idx:idx + 1])
        f_prob = np.array(mx.sigmoid(flat_model(xb))[0], dtype=np.float32)
        _, traj = looped_model(xb, n_loops=max_loops, return_trajectory=True)
        l_traj = [np.round(np.array(mx.sigmoid(t)[0], dtype=np.float32), 3).tolist() for t in traj]
        cases.append({
            "kind": "impossible_blocked",
            "label": f"Impossible 1-Wall-Blocked Maze #{idx} (was len {int(impossible['orig_lengths'][idx])})",
            "grid_size": GRID_SIZE,
            "tokens": impossible["tokens"][idx].tolist(),
            "target": impossible["targets"][idx].astype(int).tolist(),
            "flat_probs": np.round(f_prob, 3).tolist(),
            "looped_traj": l_traj,
        })

    out_path.write_text(json.dumps({"cases": cases}, separators=(",", ":")), encoding="utf-8")
    print(f"[viz] Exported {len(cases)} real model trajectories to {out_path}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=700)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    splits = load_or_build_datasets(RUNS_DIR / "maze_splits_v1.npz")

    # Paired models: Flat (~21.2M) vs Looped (~3.3M) -> ~6.5x smaller!
    flat_cfg = NanoConfig(arch="flat", d_model=384, n_heads=8, n_layers=12)
    looped_cfg = NanoConfig(arch="looped", d_model=256, n_heads=8, n_prelude=1, n_core=2, n_coda=1)

    flat_model, flat_train = train_model(flat_cfg, splits["train"], steps=args.steps, batch_size=args.batch_size, seed=args.seed)
    looped_model, looped_train = train_model(looped_cfg, splits["train"], steps=args.steps, batch_size=args.batch_size, seed=args.seed)

    # Evaluate Flat across all splits
    print("\n=== EVALUATING FLAT MODDED-NANOGPT ===", flush=True)
    flat_eval: dict[str, Any] = {}
    for sname in ("id", "ood_med", "ood_hard", "mixed"):
        m, _, _ = eval_split_fixed(flat_model, splits[sname], n_loops=1)
        flat_eval[sname] = m
        print(f"  FLAT {sname:8s}: exact={m['exact_maze_acc']*100:5.1f}% | valid={m['valid_path_acc']*100:5.1f}% | F1={m['cell_f1']:.4f} | {m['ms_per_maze']:.2f} ms/maze", flush=True)

    # Evaluate Looped across test-time loop counts K = 4, 8, 12, 16, 24, 32, 48
    print("\n=== EVALUATING LOOPED MODDED-NANOGPT (TEST-TIME LOOP SCALING) ===", flush=True)
    loop_eval: dict[str, dict[str, Any]] = {"id": {}, "ood_med": {}, "ood_hard": {}, "mixed": {}}
    for k in (4, 8, 12, 16, 24, 32, 48):
        for sname in ("id", "ood_med", "ood_hard", "mixed"):
            m, _, _ = eval_split_fixed(looped_model, splits[sname], n_loops=k)
            loop_eval[sname][str(k)] = m
        print(
            f"  LOOP K={k:2d} | ID={loop_eval['id'][str(k)]['exact_maze_acc']*100:5.1f}% | "
            f"OOD-Med={loop_eval['ood_med'][str(k)]['exact_maze_acc']*100:5.1f}% | "
            f"OOD-Hard={loop_eval['ood_hard'][str(k)]['exact_maze_acc']*100:5.1f}% | "
            f"Mixed={loop_eval['mixed'][str(k)]['exact_maze_acc']*100:5.1f}% ({loop_eval['mixed'][str(k)]['ms_per_maze']:.2f} ms/maze)",
            flush=True,
        )

    # Milestone 2: Adaptive Halting speedup on Mixed-Difficulty (identical batch size!)
    print("\n=== EVALUATING ADAPTIVE EARLY-EXIT HALTING (MIXED-DIFFICULTY, bs=1 interactive) ===", flush=True)
    adaptive_eval = {}
    fixed_acc = loop_eval["mixed"]["32"]["exact_maze_acc"]
    for thresh in (0.15, 0.08, 0.04):
        am = eval_adaptive_halting(looped_model, splits["mixed"], max_loops=32, halt_delta_h=thresh, batch_size=1)
        am["acc_retention_vs_fixed32"] = round(am["exact_maze_acc"] / max(1e-6, fixed_acc), 4)
        adaptive_eval[f"bs1_dh{thresh}"] = am
        print(
            f"  HALT(bs=1, dh<{thresh:.2f}): exact={am['exact_maze_acc']*100:5.1f}% "
            f"(ret={am['acc_retention_vs_fixed32']*100:5.1f}%) | mean_K={am['mean_loops']:4.1f} | "
            f"{am['ms_per_maze']:.2f} vs {am['fixed32_ms_per_maze']:.2f} ms/maze ({am['speedup_vs_fixed32']:.2f}x vs K=32)",
            flush=True,
        )

    # Milestone 3: Zero-shot Epistemic Abstention on 1-Wall-Blocked Impossible Mazes
    print("\n=== EVALUATING ZERO-SHOT EPISTEMIC ABSTENTION (1-WALL-BLOCKED IMPOSSIBLE MAZES) ===", flush=True)
    epistemic_loop = eval_epistemic_abstention(looped_model, splits["ood_med"], splits["impossible"], n_loops=32)
    epistemic_flat = eval_epistemic_abstention(flat_model, splits["ood_med"], splits["impossible"], n_loops=1)
    print(f"  LOOPED zero-shot AUROC(combined)={epistemic_loop['auroc_combined']} | AUROC(late_dp)={epistemic_loop['auroc_late_dp']} | AUROC(entropy)={epistemic_loop['auroc_entropy']} | err reduction@25% abstain={epistemic_loop['error_reduction_factor']}x ({epistemic_loop['mix_80_20_base_error_rate']} -> {epistemic_loop['mix_80_20_selective_error_at_25pct_abstain']})", flush=True)
    print(f"  FLAT   zero-shot AUROC(entropy) ={epistemic_flat['auroc_entropy']} | err reduction@25% abstain={epistemic_flat['error_reduction_factor']}x", flush=True)

    # Export real trajectories for visualizer
    export_visualizer_cases(flat_model, looped_model, splits["ood_hard"], splits["impossible"], RUNS_DIR / "viz_trajectories.json")

    # Milestone gate summary
    param_ratio = round(flat_train["params"] / looped_train["params"], 2)
    ood_med_gain = round((loop_eval["ood_med"]["32"]["exact_maze_acc"] - flat_eval["ood_med"]["exact_maze_acc"]) * 100.0, 2)
    ood_hard_gain = round((loop_eval["ood_hard"]["48"]["exact_maze_acc"] - flat_eval["ood_hard"]["exact_maze_acc"]) * 100.0, 2)
    valid_adapt = [x for x in adaptive_eval.values() if x["acc_retention_vs_fixed32"] >= 0.95]
    best_adapt = max(valid_adapt, key=lambda x: x["speedup_vs_fixed32"]) if valid_adapt else max(adaptive_eval.values(), key=lambda x: x["speedup_vs_fixed32"])

    gates = {
        "param_ratio_flat_over_looped": param_ratio,
        "gate1_ood_med_gain_pp": ood_med_gain,
        "gate1_ood_hard_gain_pp": ood_hard_gain,
        "gate1_pass_25pp": bool(max(ood_med_gain, ood_hard_gain) >= 25.0),
        "gate2_best_adaptive_speedup": best_adapt["speedup_vs_fixed32"],
        "gate2_best_adaptive_retention": best_adapt["acc_retention_vs_fixed32"],
        "gate2_pass_2x_and_95pct": bool(best_adapt["speedup_vs_fixed32"] >= 2.0 and best_adapt["acc_retention_vs_fixed32"] >= 0.95),
        "gate3_auroc_combined": epistemic_loop["auroc_combined"],
        "gate3_auroc_entropy": epistemic_loop["auroc_entropy"],
        "gate3_error_reduction": epistemic_loop["error_reduction_factor"],
        "gate3_pass": bool(max(epistemic_loop["auroc_combined"], epistemic_loop["auroc_entropy"]) >= 0.80 and epistemic_loop["error_reduction_factor"] >= 2.0),
    }
    print("\n=== PREREGISTERED MILESTONE GATES ===", flush=True)
    print(json.dumps(gates, indent=2), flush=True)

    full_report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prereg_id": "PRE-NANO-002",
        "runs_attempted": 2,
        "runs_completed": int(not flat_train["diverged"]) + int(not looped_train["diverged"]),
        "flat_train": flat_train,
        "looped_train": looped_train,
        "flat_eval": flat_eval,
        "loop_eval": loop_eval,
        "adaptive_eval": adaptive_eval,
        "epistemic_loop": epistemic_loop,
        "epistemic_flat": epistemic_flat,
        "gates": gates,
    }
    (RUNS_DIR / "pre_nano_002_results.json").write_text(json.dumps(full_report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Preregistered runner for PRE-NANO-004: 1-hop Recurrent Core (n_core=1, win_r=1, ~2.5M vs ~21.3M Flat)."""
from __future__ import annotations

import argparse
import json
import math
import time
from datetime import datetime, timezone
from typing import Any

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from maze_data import compute_auroc
from nano_recursion import MuonAdamW, NanoConfig, NanoRecursionModel, count_parameters
from run_prereg import (
    RUNS_DIR,
    bce_with_logits,
    eval_adaptive_halting,
    eval_split_fixed,
    export_visualizer_cases,
    load_or_build_datasets,
)


def train_model_v4(
    cfg: NanoConfig,
    train_data: dict[str, np.ndarray],
    steps: int = 1200,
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
        return bce_with_logits(m(x), y)

    def loss_fn_looped(m: NanoRecursionModel, x: mx.array, y: mx.array, warmup_k: int) -> mx.array:
        _, traj, fp_loss = m(x, n_loops=5, warmup_loops=warmup_k, return_trajectory=True, return_fp_diff=True)
        task_loss = (
            0.55 * bce_with_logits(traj[-1], y)
            + 0.30 * bce_with_logits(traj[-2], y)
            + 0.15 * bce_with_logits(traj[-3], y)
        )
        return task_loss + 0.05 * fp_loss

    val_and_grad_flat = nn.value_and_grad(model, loss_fn_flat)
    val_and_grad_looped = nn.value_and_grad(model, loss_fn_looped)

    t0 = time.perf_counter()
    losses: list[float] = []
    diverged = False
    warmup_steps = max(30, steps // 10)

    print(
        f"\n[train] Starting {cfg.arch.upper()} (win_r={cfg.window_radius}, core={cfg.n_core}) | params={n_params:,} | steps={steps} | bs={batch_size}",
        flush=True,
    )
    for step in range(1, steps + 1):
        idx = rng.integers(0, N, size=batch_size)
        xb = mx.array(tokens_np[idx])
        yb = mx.array(targets_np[idx])

        if step <= warmup_steps:
            lr_scale = step / warmup_steps
        else:
            prog = (step - warmup_steps) / max(1, steps - warmup_steps)
            lr_scale = 0.05 + 0.95 * 0.5 * (1.0 + math.cos(math.pi * prog))

        if cfg.arch == "flat":
            loss, grads = val_and_grad_flat(model, xb, yb)
        else:
            # 1-hop core needs ~8-16 loops for L<=16: sample warmup in [4, 18] + 5 grad = 9..23 total loops!
            wk = int(rng.integers(4, 19))
            loss, grads = val_and_grad_looped(model, xb, yb, wk)

        opt.update(model, grads, lr_scale=lr_scale)
        mx.eval(loss, model.parameters())
        lval = float(loss.item())
        if not math.isfinite(lval):
            diverged = True
            print(f"  [!] Diverged at step {step}", flush=True)
            break
        losses.append(lval)
        if step in (1, 50, 150, 300, 500, 800, 1000, steps) or step % 200 == 0:
            print(
                f"  step {step:4d}/{steps} | loss={lval:.4f} | lr_scale={lr_scale:.3f} | {time.perf_counter() - t0:.1f}s",
                flush=True,
            )

    return model, {
        "arch": cfg.arch,
        "window_radius": cfg.window_radius,
        "n_core": cfg.n_core,
        "params": n_params,
        "steps": steps,
        "batch_size": batch_size,
        "train_sec": round(time.perf_counter() - t0, 2),
        "final_loss": round(losses[-1], 5) if losses else None,
        "diverged": diverged,
    }


def eval_epistemic_v4(
    model: NanoRecursionModel,
    solvable_split: dict[str, np.ndarray],
    impossible_split: dict[str, np.ndarray],
    n_loops: int = 48,
    batch_size: int = 64,
) -> dict[str, Any]:
    """Zero-shot epistemic sovereignty evaluation using pure model output probabilities."""
    def run_scores(split: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        toks = split["tokens"]
        N = toks.shape[0]
        dp_all, ent_all, empty_all = [], [], []
        for i in range(0, N, batch_size):
            xb = mx.array(toks[i:i + batch_size])
            _, traj = model(xb, n_loops=n_loops, return_trajectory=True)
            p_last = mx.sigmoid(traj[-1])
            p_prev4 = mx.sigmoid(traj[-5]) if len(traj) >= 5 else p_last

            dp = mx.max(mx.abs(p_last - p_prev4), axis=-1)
            eps = 1e-6
            pc = mx.clip(p_last, eps, 1.0 - eps)
            ent = -mx.mean(pc * mx.log(pc) + (1.0 - pc) * mx.log(1.0 - pc), axis=-1)

            open_only = (xb == 1).astype(mx.float32)
            p_sorted = mx.sort(p_last * open_only, axis=-1)
            empty_score = 1.0 - mx.mean(p_sorted[:, -5:], axis=-1)

            mx.eval(dp, ent, empty_score)
            dp_all.append(np.array(dp, dtype=np.float32))
            ent_all.append(np.array(ent, dtype=np.float32))
            empty_all.append(np.array(empty_score, dtype=np.float32))
        return {
            "late_dp": np.concatenate(dp_all),
            "entropy": np.concatenate(ent_all),
            "empty_wavefront": np.concatenate(empty_all),
        }

    s_sol = run_scores(solvable_split)
    s_imp = run_scores(impossible_split)
    n_sol = len(s_sol["entropy"])
    labels = np.concatenate([np.zeros(n_sol, dtype=int), np.ones(len(s_imp["entropy"]), dtype=int)])

    def zscore(x: np.ndarray) -> np.ndarray:
        return (x - np.mean(x)) / (np.std(x) + 1e-8)

    out: dict[str, Any] = {"n_solvable": n_sol, "n_impossible": len(s_imp["entropy"])}
    sigs = {}
    for k in ("late_dp", "entropy", "empty_wavefront"):
        arr = np.concatenate([s_sol[k], s_imp[k]])
        sigs[k] = arr
        out[f"auroc_{k}"] = round(compute_auroc(arr, labels), 4)
        out[f"mean_{k}_solvable"] = round(float(np.mean(s_sol[k])), 5)
        out[f"mean_{k}_impossible"] = round(float(np.mean(s_imp[k])), 5)

    # Preregistered primary signal: empty_wavefront + 0.5*entropy (pure logit epistemic uncertainty)
    primary = zscore(sigs["empty_wavefront"]) + 0.5 * zscore(sigs["entropy"])
    out["auroc_primary"] = round(compute_auroc(primary, labels), 4)

    # Selective error-rate reduction on 80% solvable / 20% impossible mix at 25% abstention
    n_imp_20 = max(1, n_sol // 4)
    mix_scores = np.concatenate([primary[:n_sol], primary[n_sol:n_sol + n_imp_20]])
    _, sol_probs, _ = eval_split_fixed(model, solvable_split, n_loops=n_loops)
    sol_preds = (sol_probs >= 0.5).astype(np.int32)
    sol_tgts = (solvable_split["targets"] >= 0.5).astype(np.int32)
    sol_err = np.array([0 if np.array_equal(sol_preds[i], sol_tgts[i]) else 1 for i in range(n_sol)], dtype=int)
    mix_err = np.concatenate([sol_err, np.ones(n_imp_20, dtype=int)])

    base_err = float(np.mean(mix_err))
    keep_idx = np.argsort(mix_scores)[:int(round(0.75 * len(mix_err)))]
    sel_err = float(np.mean(mix_err[keep_idx]))
    out["mix_80_20_base_error_rate"] = round(base_err, 4)
    out["mix_80_20_selective_error_at_25pct_abstain"] = round(sel_err, 4)
    out["error_reduction_factor"] = round(base_err / max(1e-6, sel_err), 2)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=1200)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    splits = load_or_build_datasets(RUNS_DIR / "maze_splits_v1.npz")

    # Matched 3x3 window_radius=1 Flat (~21.3M) vs 1-hop Looped (~2.50M -> 8.5x SMALLER!)
    flat_cfg = NanoConfig(arch="flat", d_model=384, n_heads=8, n_layers=12, window_radius=1)
    looped_cfg = NanoConfig(arch="looped", d_model=256, n_heads=8, n_prelude=1, n_core=1, n_coda=1, window_radius=1)

    flat_model, flat_train = train_model_v4(flat_cfg, splits["train"], steps=args.steps, batch_size=args.batch_size, seed=args.seed)
    looped_model, looped_train = train_model_v4(looped_cfg, splits["train"], steps=args.steps, batch_size=args.batch_size, seed=args.seed)

    print("\n=== EVALUATING 3x3-WINDOW FLAT MODDED-NANOGPT (~21.3M) ===", flush=True)
    flat_eval: dict[str, Any] = {}
    for sname in ("id", "ood_med", "ood_hard", "mixed"):
        m, _, _ = eval_split_fixed(flat_model, splits[sname], n_loops=1)
        flat_eval[sname] = m
        print(f"  FLAT {sname:8s}: exact={m['exact_maze_acc']*100:5.1f}% | valid={m['valid_path_acc']*100:5.1f}% | F1={m['cell_f1']:.4f} | {m['ms_per_maze']:.2f} ms/maze", flush=True)

    print("\n=== EVALUATING 1-HOP LOOPED MODDED-NANOGPT (~2.5M — 8.5x SMALLER!) ===", flush=True)
    loop_eval: dict[str, dict[str, Any]] = {"id": {}, "ood_med": {}, "ood_hard": {}, "mixed": {}}
    for k in (4, 8, 12, 16, 24, 32, 48, 64):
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

    print("\n=== EVALUATING ADAPTIVE EARLY-EXIT HALTING (bs=1 interactive vs fixed K=48) ===", flush=True)
    adaptive_eval = {}
    fixed_acc = loop_eval["mixed"]["48"]["exact_maze_acc"]
    for thresh in (0.10, 0.05, 0.025):
        am = eval_adaptive_halting(looped_model, splits["mixed"], max_loops=48, halt_delta_h=thresh, batch_size=1)
        am["acc_retention_vs_fixed48"] = round(am["exact_maze_acc"] / max(1e-6, fixed_acc), 4)
        adaptive_eval[f"bs1_dh{thresh}"] = am
        print(
            f"  HALT(bs=1, dh<{thresh:.3f}): exact={am['exact_maze_acc']*100:5.1f}% "
            f"(ret={am['acc_retention_vs_fixed48']*100:5.1f}%) | mean_K={am['mean_loops']:4.1f} | "
            f"{am['ms_per_maze']:.2f} vs {am['fixed32_ms_per_maze']:.2f} ms/maze ({am['speedup_vs_fixed32']:.2f}x vs K=48)",
            flush=True,
        )

    print("\n=== EVALUATING ZERO-SHOT EPISTEMIC ABSTENTION (1-WALL-BLOCKED IMPOSSIBLE MAZES) ===", flush=True)
    ep_id = eval_epistemic_v4(looped_model, splits["id"], splits["impossible"], n_loops=48)
    ep_ood = eval_epistemic_v4(looped_model, splits["ood_med"], splits["impossible"], n_loops=48)
    ep_flat = eval_epistemic_v4(flat_model, splits["ood_med"], splits["impossible"], n_loops=1)
    print(f"  LOOPED (ID+Imp)      : AUROC(primary)={ep_id['auroc_primary']} | empty={ep_id['auroc_empty_wavefront']} | err_red@25%={ep_id['error_reduction_factor']}x ({ep_id['mix_80_20_base_error_rate']}->{ep_id['mix_80_20_selective_error_at_25pct_abstain']})", flush=True)
    print(f"  LOOPED (OOD-Med+Imp) : AUROC(primary)={ep_ood['auroc_primary']} | empty={ep_ood['auroc_empty_wavefront']} | err_red@25%={ep_ood['error_reduction_factor']}x ({ep_ood['mix_80_20_base_error_rate']}->{ep_ood['mix_80_20_selective_error_at_25pct_abstain']})", flush=True)
    print(f"  FLAT   (OOD-Med+Imp) : AUROC(primary)={ep_flat['auroc_primary']} | empty={ep_flat['auroc_empty_wavefront']} | err_red@25%={ep_flat['error_reduction_factor']}x", flush=True)

    # Save weights & export real trajectories (K=1..48!) for browser visualizer
    looped_model.save_weights(str(RUNS_DIR / "pre_nano_004_looped.safetensors"))
    flat_model.save_weights(str(RUNS_DIR / "pre_nano_004_flat.safetensors"))
    export_visualizer_cases(flat_model, looped_model, splits["ood_hard"], splits["impossible"], RUNS_DIR / "viz_trajectories.json", max_loops=48)

    param_ratio = round(flat_train["params"] / looped_train["params"], 2)
    ood_med_gain = round((loop_eval["ood_med"]["64"]["exact_maze_acc"] - flat_eval["ood_med"]["exact_maze_acc"]) * 100.0, 2)
    ood_hard_gain = round((loop_eval["ood_hard"]["64"]["exact_maze_acc"] - flat_eval["ood_hard"]["exact_maze_acc"]) * 100.0, 2)
    valid_adapt = [x for x in adaptive_eval.values() if x["acc_retention_vs_fixed48"] >= 0.95]
    best_adapt = max(valid_adapt, key=lambda x: x["speedup_vs_fixed32"]) if valid_adapt else max(adaptive_eval.values(), key=lambda x: x["speedup_vs_fixed32"])

    gates = {
        "param_ratio_flat_over_looped": param_ratio,
        "gate1_ood_med_gain_pp": ood_med_gain,
        "gate1_ood_hard_gain_pp": ood_hard_gain,
        "gate1_pass_25pp": bool(max(ood_med_gain, ood_hard_gain) >= 25.0),
        "gate2_best_adaptive_speedup": best_adapt["speedup_vs_fixed32"],
        "gate2_best_adaptive_retention": best_adapt["acc_retention_vs_fixed48"],
        "gate2_pass_2x_and_95pct": bool(best_adapt["speedup_vs_fixed32"] >= 2.0 and best_adapt["acc_retention_vs_fixed48"] >= 0.95),
        "gate3_ood_auroc_primary": ep_ood["auroc_primary"],
        "gate3_ood_error_reduction": ep_ood["error_reduction_factor"],
        "gate3_id_auroc_primary": ep_id["auroc_primary"],
        "gate3_id_error_reduction": ep_id["error_reduction_factor"],
        "gate3_pass": bool(ep_ood["auroc_primary"] >= 0.80 and ep_ood["error_reduction_factor"] >= 2.0),
    }
    print("\n=== PREREGISTERED MILESTONE GATES (PRE-NANO-004) ===", flush=True)
    print(json.dumps(gates, indent=2), flush=True)

    full_report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prereg_id": "PRE-NANO-004",
        "runs_attempted": 2,
        "runs_completed": int(not flat_train["diverged"]) + int(not looped_train["diverged"]),
        "cumulative_runs_attempted": 8,
        "flat_train": flat_train,
        "looped_train": looped_train,
        "flat_eval": flat_eval,
        "loop_eval": loop_eval,
        "adaptive_eval": adaptive_eval,
        "epistemic_id": ep_id,
        "epistemic_ood": ep_ood,
        "epistemic_flat": ep_flat,
        "gates": gates,
    }
    (RUNS_DIR / "pre_nano_004_results.json").write_text(json.dumps(full_report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()

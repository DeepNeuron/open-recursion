#!/usr/bin/env python3
"""PRE-NANO-025: 3-Seed Replication of Attention-Head Horizon-Dial Discovery (seeds 42, 123, 777).

Trains independent 2.50M looped maze checkpoints for seeds 123 and 777 (exact PRE-NANO-004 setup:
1200 steps, batch=64, solvable L<=16 only), runs strict leak-free Probe100 -> untouched Held400 /
Hard500 single-head ablation + minimal scalar head-gain surgery (zero retraining!), and aggregates
exact 3-seed mean +/- std alongside seed 42 (PR #400).
"""
from __future__ import annotations

import datetime
import json
import pathlib
import time

import mlx.core as mx
import numpy as np

from maze_data import verify_predictions_exact
from nano_recursion import NanoConfig, NanoRecursionModel
from run_pre_nano_004 import train_model_v4
from run_prereg import load_or_build_datasets
from wsp_surgeon_v2 import apply_maze_knobs, eval_maze_twins_129w


def probe_and_dial_seed(model: NanoRecursionModel, splits: dict, seed: int) -> dict:
    orig = {
        "proj": np.asarray(model.core[0].proj.weight).copy(),
        "dwconv": np.asarray(model.core[0].dwconv.weight).copy(),
        "fc2": np.asarray(model.core[0].fc2.weight).copy(),
        "recall": np.asarray(model.recall_proj.weight).copy(),
    }
    probe_t, probe_y = splits["ood_med"]["tokens"][:100], splits["ood_med"]["targets"][:100]
    held_t, held_y = splits["ood_med"]["tokens"][100:], splits["ood_med"]["targets"][100:]
    id_t, id_y = splits["id"]["tokens"], splits["id"]["targets"]
    hard_t, hard_y = splits["ood_hard"]["tokens"], splits["ood_hard"]["targets"]

    def eval_exact(toks, tgts, k=128) -> float:
        ps = []
        for s in range(0, len(toks), 128):
            p = mx.sigmoid(model(mx.array(toks[s : s + 128]), n_loops=k))
            mx.eval(p)
            ps.append(np.asarray(p, dtype=np.float32))
        return float(verify_predictions_exact(toks, tgts, np.concatenate(ps))["exact_maze_acc"])

    base_knobs = {f"head_{h}": 1.0 for h in range(8)}
    base_knobs.update({"dwconv": 1.0, "fc2": 1.0, "recall": 1.0})
    apply_maze_knobs(model, orig, base_knobs)

    base_id = eval_exact(id_t, id_y, k=64)
    base_probe = eval_exact(probe_t, probe_y, k=96)
    base_held = eval_exact(held_t, held_y, k=96)
    base_hard = eval_exact(hard_t, hard_y, k=128)
    base_tw_hard = eval_maze_twins_129w(model, hard_t, hard_y, k=128)["auroc"]

    # 1. Per-head single-ablation sensitivity spectrum strictly on Probe100!
    head_deltas = {}
    for h in range(8):
        k_ab = dict(base_knobs)
        k_ab[f"head_{h}"] = 0.0
        apply_maze_knobs(model, orig, k_ab)
        acc_p = eval_exact(probe_t, probe_y, k=96)
        head_deltas[f"head_{h}"] = round(acc_p - base_probe, 4)

    # Identify suppressor head(s) (positive gain when silenced) & helper heads (negative drop when silenced)
    sorted_heads = sorted(range(8), key=lambda h: head_deltas[f"head_{h}"], reverse=True)
    top_sup = sorted_heads[0]
    top_sup_delta = head_deltas[f"head_{top_sup}"]
    # Helper heads: heads whose silencing hurts Probe100 by >= 15 pp
    helpers = [h for h in range(8) if head_deltas[f"head_{h}"] <= -0.15]

    # 2. Leak-free coordinate search strictly on Probe100 (+ ID check on first 100 ID mazes)
    best_knobs = dict(base_knobs)
    best_score = base_probe
    # First sweep suppressing top-1 and top-2 suppressor heads + boosting helpers
    for sup_scale in (0.0, 0.05, 0.15, 0.30, 0.50):
        for sup2_scale in (1.0, 0.05, 0.25):
            for h_boost in (1.0, 1.15, 1.25, 1.40):
                cand = dict(base_knobs)
                cand[f"head_{top_sup}"] = sup_scale
                if head_deltas[f"head_{sorted_heads[1]}"] > 0.0:
                    cand[f"head_{sorted_heads[1]}"] = sup2_scale
                for hh in helpers[:3]:
                    cand[f"head_{hh}"] = h_boost
                apply_maze_knobs(model, orig, cand)
                ap = eval_exact(probe_t, probe_y, k=128)
                if ap > best_score + 1e-6:
                    aid_p = eval_exact(id_t[:100], id_y[:100], k=64)
                    if aid_p >= 0.99:
                        best_score = ap
                        best_knobs = dict(cand)

    # Also test gentle coordinate refinement over all 8 head gains strictly on Probe100
    for h in range(8):
        cur_v = best_knobs[f"head_{h}"]
        for v in (0.0, 0.05, 0.25, 0.5, 1.0, 1.25, 1.5):
            if abs(v - cur_v) < 1e-6:
                continue
            cand = dict(best_knobs)
            cand[f"head_{h}"] = v
            apply_maze_knobs(model, orig, cand)
            ap = eval_exact(probe_t, probe_y, k=128)
            if ap > best_score + 1e-6:
                aid_p = eval_exact(id_t[:100], id_y[:100], k=64)
                if aid_p >= 0.99:
                    best_score = ap
                    best_knobs = dict(cand)

    # Evaluate final locked dial strictly on UNTOUCHED Held400, Hard500, ID500, and 129-wall twins!
    apply_maze_knobs(model, orig, best_knobs)
    dial_id = eval_exact(id_t, id_y, k=64)
    dial_held = eval_exact(held_t, held_y, k=128)
    dial_hard = eval_exact(hard_t, hard_y, k=128)
    dial_tw_med = eval_maze_twins_129w(model, held_t, held_y, k=128)["auroc"]
    dial_tw_hard = eval_maze_twins_129w(model, hard_t, hard_y, k=128)["auroc"]

    print(
        f"  [SEED {seed} HORIZON DIAL] top_sup=head_{top_sup} ({top_sup_delta*100:+.1f} pp on Probe100) | "
        f"Base: ID={base_id*100:.1f}% Held400={base_held*100:.1f}% Hard500={base_hard*100:.1f}% (tw={base_tw_hard:.3f}) -> "
        f"Dial: ID={dial_id*100:.1f}% Held400={dial_held*100:.1f}% Hard500={dial_hard*100:.1f}% (tw_med={dial_tw_med:.4f}, tw_hard={dial_tw_hard:.4f})",
        flush=True,
    )
    return {
        "seed": seed,
        "head_deltas_probe100": head_deltas,
        "top_suppressor_head": f"head_{top_sup}",
        "top_suppressor_delta_pp": round(top_sup_delta * 100.0, 2),
        "best_knobs": best_knobs,
        "base_id": round(base_id, 4),
        "base_held400": round(base_held, 4),
        "base_hard500": round(base_hard, 4),
        "base_twins_hard_auroc": round(base_tw_hard, 4),
        "dial_id": round(dial_id, 4),
        "dial_held400": round(dial_held, 4),
        "dial_hard500": round(dial_hard, 4),
        "dial_twins_med_auroc": round(dial_tw_med, 4),
        "dial_twins_hard_auroc": round(dial_tw_hard, 4),
    }


def agg(vals: list[float]) -> dict:
    a = np.array(vals, dtype=np.float64)
    return {"mean": round(float(a.mean()), 4), "std": round(float(a.std(ddof=1)), 4), "values": [round(float(v), 4) for v in vals]}


def main() -> None:
    t0 = time.perf_counter()
    splits = load_or_build_datasets(pathlib.Path("runs/maze_splits_v1.npz"))
    cfg = NanoConfig(arch="looped", d_model=256, n_heads=8, n_prelude=1, n_core=1, n_coda=1, window_radius=1)

    # Seed 42 from existing frozen PR #400 checkpoint!
    m42 = NanoRecursionModel(cfg)
    m42.load_weights("runs/pre_nano_004_looped.safetensors")
    mx.eval(m42.parameters())
    r42 = probe_and_dial_seed(m42, splits, seed=42)

    # Fresh independent training + zero-retraining dial for seeds 123 and 777!
    results = [r42]
    for sd in (123, 777):
        mdl, tr_info = train_model_v4(cfg, splits["train"], steps=1200, batch_size=64, seed=sd)
        mdl.save_weights(f"runs/pre_nano_025_maze_looped_seed{sd}.safetensors")
        r = probe_and_dial_seed(mdl, splits, seed=sd)
        r["train_sec"] = tr_info["train_sec"]
        results.append(r)

    summ = {
        "top_suppressor_delta_pp": agg([r["top_suppressor_delta_pp"] for r in results]),
        "base_held400": agg([r["base_held400"] for r in results]),
        "base_hard500": agg([r["base_hard500"] for r in results]),
        "base_twins_hard_auroc": agg([r["base_twins_hard_auroc"] for r in results]),
        "dial_id": agg([r["dial_id"] for r in results]),
        "dial_held400": agg([r["dial_held400"] for r in results]),
        "dial_hard500": agg([r["dial_hard500"] for r in results]),
        "dial_twins_med_auroc": agg([r["dial_twins_med_auroc"] for r in results]),
        "dial_twins_hard_auroc": agg([r["dial_twins_hard_auroc"] for r in results]),
    }

    gates = {
        "gate1_suppressor_head_emergence": bool(sum(1 for r in results if r["top_suppressor_delta_pp"] >= 10.0) >= 2),
        "gate2_3seed_ood_hard_unlock": bool(summ["base_hard500"]["mean"] <= 0.05 and summ["dial_hard500"]["mean"] >= 0.75 and summ["dial_id"]["mean"] >= 0.99),
        "gate3_3seed_129w_twins": bool(summ["dial_twins_hard_auroc"]["mean"] >= 0.85),
    }
    gates["all_pass"] = all(gates.values())

    report = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-025",
        "total_sec": round(time.perf_counter() - t0, 1),
        "per_seed": {str(r["seed"]): r for r in results},
        "summary_3seed": summ,
        "gates": gates,
    }
    out_p = pathlib.Path("runs/pre_nano_025_maze_3seed_dial.json")
    out_p.write_text(json.dumps(report, indent=2))
    print("\n=== 3-SEED MAZE HORIZON-DIAL SUMMARY (42, 123, 777) ===", flush=True)
    print(f"  Base OOD-Hard(500)      : {summ['base_hard500']['mean']*100:.2f}% +/- {summ['base_hard500']['std']*100:.2f}%  -> Dial: {summ['dial_hard500']['mean']*100:.2f}% +/- {summ['dial_hard500']['std']*100:.2f}%")
    print(f"  Base Held400 (OOD-Med)  : {summ['base_held400']['mean']*100:.2f}% +/- {summ['base_held400']['std']*100:.2f}%  -> Dial: {summ['dial_held400']['mean']*100:.2f}% +/- {summ['dial_held400']['std']*100:.2f}%")
    print(f"  Dial ID(500)            : {summ['dial_id']['mean']*100:.2f}% +/- {summ['dial_id']['std']*100:.2f}%")
    print(f"  129w Hard Twins AUROC   : {summ['base_twins_hard_auroc']['mean']:.4f} +/- {summ['base_twins_hard_auroc']['std']:.4f} -> Dial: {summ['dial_twins_hard_auroc']['mean']:.4f} +/- {summ['dial_twins_hard_auroc']['std']:.4f}")
    print("GATES:", json.dumps(gates, indent=2), flush=True)


if __name__ == "__main__":
    main()

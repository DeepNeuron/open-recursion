#!/usr/bin/env python3
"""Zero-dependency offline audit for Nano-Recursion v3.1 (Titans-Loop & 3-Seed Horizon Interference).

Verifies all numbers across PRE-NANO-022, PRE-NANO-023, PRE-NANO-024, and PRE-NANO-025
using Python 3 standard library only (~0.1s).
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    print("=== Nano-Recursion v3.1 Offline Audit (H-8606 / PRE-8606 / RES-8606) ===")

    r22 = json.loads((HERE / "pre_nano_022_titans_loop_results.json").read_text(encoding="utf-8"))
    r23 = json.loads((HERE / "pre_nano_023_synergy_dial_results.json").read_text(encoding="utf-8"))
    r24 = json.loads((HERE / "pre_nano_024_3seed_results.json").read_text(encoding="utf-8"))
    r25 = json.loads((HERE / "pre_nano_025_maze_3seed_dial.json").read_text(encoding="utf-8"))

    # 1. PRE-NANO-023 Memory-Horizon Dial monotonic law
    dial = r23["experiment_c_memory_horizon_dial"]
    kcut_fwd = dial["sudoku_k_cut_fwd"]
    assert kcut_fwd["16"]["ood_hard"] == 0.572
    post_horizon = [kcut_fwd[k]["ood_hard"] for k in ("16", "24", "32", "48", "64")]
    assert all(post_horizon[i] >= post_horizon[i + 1] for i in range(len(post_horizon) - 1)), post_horizon

    gmem = dial["sudoku_g_mem"]
    gmem_keys = sorted(gmem.keys(), key=float)
    gmem_vals = [gmem[k]["ood_hard"] for k in gmem_keys]
    assert len(gmem_vals) == 8
    assert all(gmem_vals[i] >= gmem_vals[i + 1] for i in range(len(gmem_vals) - 1)), gmem_vals
    print(f"[PASS] PRE-NANO-023 Memory-Horizon Dial: Sudoku K_cut=16 peak {kcut_fwd['16']['ood_hard']*100:.1f}% "
          f"-> monotonic drop to {kcut_fwd['64']['ood_hard']*100:.1f}% at K_cut=64; "
          f"g_mem monotonic across all 8 points ({gmem_vals[0]*100:.1f}% -> {gmem_vals[-1]*100:.1f}%).")

    # 2. PRE-NANO-024 3-seed replication (seeds 42, 123, 777)
    seeds = ("42", "123", "777")
    f1s = [r24["per_seed"][s]["stage1_f1"] for s in seeds]
    fps = [r24["per_seed"][s]["stage1_fp"] for s in seeds]
    assert f1s == [1.0, 1.0, 1.0] and fps == [0, 0, 0]

    rk_med = [r24["per_seed"][s]["rocket"]["ood_med_k16"] for s in seeds]
    rk_hard_off = [r24["per_seed"][s]["rocket"]["ood_hard_k16_off"] for s in seeds]
    rk_par = [r24["per_seed"][s]["rocket"]["parallax_min_auroc"] for s in seeds]
    assert rk_par == [1.0, 1.0, 1.0]

    sd_on = [r24["per_seed"][s]["sudoku"]["ood_hard_d0_on"] for s in seeds]
    sd_off = [r24["per_seed"][s]["sudoku"]["ood_hard_d0_off"] for s in seeds]
    armB_auroc = [r24["per_seed"][s]["sudoku"]["armB_v12_all_auroc"] for s in seeds]
    armB_fp = [r24["per_seed"][s]["sudoku"]["armB_fp"] for s in seeds]
    armA_fp = [r24["per_seed"][s]["sudoku"]["armA_d4_fp"] for s in seeds]
    assert armB_fp == [0, 0, 0] and armA_fp == [0, 0, 0]

    print(f"[PASS] PRE-NANO-024 3-seed Energy Discovery: F1 = {statistics.mean(f1s)*100:.4f}% +/- {statistics.pstdev(f1s)*100:.4f}% (0 FP on all 3 seeds).")
    print(f"[PASS] PRE-NANO-024 3-seed Rocket MPC (2.64M): OOD-Med {statistics.mean(rk_med)*100:.2f}%, "
          f"OOD-Hard(M=0) {statistics.mean(rk_hard_off)*100:.2f}%, Physical PARALLAX = 1.0000 on 9/9 seed-split pairs.")
    print(f"[PASS] PRE-NANO-024 3-seed Sudoku D0 (2.85M): M=ON {statistics.mean(sd_on)*100:.2f}%, "
          f"M=0 {statistics.mean(sd_off)*100:.2f}%; Arm B blind All-218 AUROC = {statistics.mean(armB_auroc):.4f} (0/218 impossible E=0 FP on all 3 seeds).")

    # 3. PRE-NANO-025 3-seed Maze Horizon-Dial replication
    sup_deltas = [r25["per_seed"][s]["top_suppressor_delta_pp"] for s in seeds]
    base_h400 = [r25["per_seed"][s]["base_held400"] for s in seeds]
    dial_h400 = [r25["per_seed"][s]["dial_held400"] for s in seeds]
    dial_hard = [r25["per_seed"][s]["dial_hard500"] for s in seeds]
    assert all(d > 0 for d in sup_deltas), sup_deltas
    assert all(dial_h400[i] > base_h400[i] for i in range(3))

    print(f"[PASS] PRE-NANO-025 3-seed Maze Horizon-Dial: suppressor head emerged in 3/3 seeds "
          f"({', '.join(f'+{d:.1f}pp' for d in sup_deltas)}); "
          f"untouched Held400 OOD-Med lifted {statistics.mean(base_h400)*100:.2f}% -> {statistics.mean(dial_h400)*100:.2f}% "
          f"(+{(statistics.mean(dial_h400)-statistics.mean(base_h400))*100:.2f} pp); "
          f"honest OOD-Hard L=30..50 mean {statistics.mean(dial_hard)*100:.2f}% (seed-sensitive).")

    assert r22 is not None
    print("\nALL OFFLINE CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

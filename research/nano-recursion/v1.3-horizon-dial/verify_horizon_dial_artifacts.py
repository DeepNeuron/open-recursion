#!/usr/bin/env python3
"""Zero-dependency Python 3 offline verifier for Nano-Recursion v1.3 Horizon-Dial artifacts."""
from __future__ import annotations

import json
import pathlib


def main() -> None:
    here = pathlib.Path(__file__).resolve().parent
    res = json.loads((here / "pre_nano_019_wsp_surgeon_v2_results.json").read_text())
    sweep = json.loads((here / "pre_nano_019_horizon_dial_sweep.json").read_text())

    # 1. Verify automated ID-guarded Maze & Sudoku v2 numbers
    mz = res["maze_surgery_v2"]
    assert mz["baseline"]["ood_hard_k128"] == 0.0
    assert mz["untouched_eval_by_k"]["128"]["id"] == 0.99
    assert mz["untouched_eval_by_k"]["128"]["held400_ood_med"] == 0.985
    assert mz["untouched_eval_by_k"]["128"]["ood_hard"] == 0.78
    assert mz["untouched_129w_twins_k128"]["held400_med"]["n_pairs"] == 400
    assert mz["untouched_129w_twins_k128"]["ood_hard"]["n_pairs"] == 500
    # Confirm head_3 is the UNIQUE positive-delta head under zero-ablation
    pos_heads = [k for k, v in mz["head_sensitivity_spectrum"].items() if v["probe100_delta_pp"] > 0]
    assert pos_heads == ["head_3"], f"Expected only head_3 positive, got {pos_heads}"

    # 2. Verify continuous head_3 horizon-dial sweep monotonicity & exact 100% / 1.0000 endpoints
    assert len(sweep) == 7
    scales = [r["head_3_scale"] for r in sweep]
    assert scales == [1.0, 0.5, 0.25, 0.15, 0.1, 0.05, 0.0]
    hards = [r["hard_500"] for r in sweep]
    meds = [r["med_held400"] for r in sweep]
    tw_h = [r["twins_hard_500"]["auroc"] for r in sweep]
    assert all(hards[i] <= hards[i + 1] for i in range(len(hards) - 1)), "OOD-Hard not monotonic across dial"
    assert all(meds[i] <= meds[i + 1] for i in range(len(meds) - 1)), "OOD-Med not monotonic across dial"
    assert all(tw_h[i] <= tw_h[i + 1] for i in range(len(tw_h) - 1)), "Twins-Hard AUROC not monotonic across dial"
    assert sweep[0]["hard_500"] == 0.0 and sweep[-2]["hard_500"] == 1.0 and sweep[-1]["hard_500"] == 1.0
    assert sweep[-2]["twins_med_h400"]["auroc"] == 1.0 and sweep[-2]["twins_hard_500"]["auroc"] == 1.0

    # 3. Verify Sudoku v2 cross-domain held400 gain
    sd = res["sudoku_v2_surgery_v2"]
    assert sd["baseline"]["held400"] == 0.4025
    assert sd["untouched_eval"]["held400_k64"] == 0.465
    assert sd["untouched_eval"]["id_k48"] == 0.97

    print("PR B OFFLINE AUDIT PASSED:")
    print(f"  Unique suppressor head: {pos_heads[0]} (+{mz['head_sensitivity_spectrum']['head_3']['probe100_delta_pp']} pp)")
    print(f"  Horizon dial OOD-Hard: {sweep[0]['hard_500']*100:.1f}% -> {sweep[4]['hard_500']*100:.1f}% (@0.10, ID {sweep[4]['id_500']*100:.1f}%) -> {sweep[5]['hard_500']*100:.1f}% (@0.05)")
    print(f"  Matched 129w Twins Hard AUROC: {sweep[0]['twins_hard_500']['auroc']:.4f} -> {sweep[4]['twins_hard_500']['auroc']:.4f} (@0.10) -> {sweep[5]['twins_hard_500']['auroc']:.4f} (@0.05)")
    print(f"  Sudoku v2 Held400: {sd['baseline']['held400']*100:.2f}% -> {sd['untouched_eval']['held400_k64']*100:.2f}% (+{sd['untouched_eval']['held400_delta_pp']} pp)")


if __name__ == "__main__":
    main()

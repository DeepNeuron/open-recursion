#!/usr/bin/env python3
"""PRE-NANO-028 (Part B): Math-PARALLAX v1.0 Specialist Scaling Curve (1.7B Kimina & 8B Goedel).

Tests whether Balanced VG-TTT breaks Mathlib Dependency Lock-In on BOTH local
4-bit MLX Lean specialist provers on the EXACT same 100-twin (200-prop) held-out
standalone zero-import Lean v4.37.1 benchmark (<=4 Lean calls max):
  1. Kimina-Prover-Distill-1.7B-4bit: Frozen 8-Shot Dual-Sided vs Balanced VG-TTT Dual-Sided
  2. Goedel-Prover-V2-8B-4bit: Frozen 8-Shot Dual-Sided vs Balanced VG-TTT One-Sided vs Balanced VG-TTT Dual-Sided
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import mlx_lm

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from math_parallax.v1_0_common import (
    build_v1_0_anchors,
    compute_metrics,
    eval_arm_v1,
    load_shuffled_items,
    make_8shot_system,
    run_balanced_lora,
)

SCRATCH = pathlib.Path("/Users/ryanbethencourt/.gemini/antigravity/brain/219feb43-531c-4625-afad-b7411b44b3c8/scratch")


def run_specialist(tag: str, model_path: str, anchors: list[dict], sys_8p: str, sys_8r: str,
                   test_items: list[dict], stream_items: list[dict], run_one_sided: bool, max_tokens: int = 440) -> dict:
    t0 = time.perf_counter()
    out_dir = pathlib.Path(f"math_parallax/v1_0_runs/{tag}")
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = SCRATCH / f"v1_0_{tag}"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Frozen 8-Shot Dual-Sided baseline (measures Mathlib Lock-In directly!)
    m_frz, tok = mlx_lm.load(model_path)
    frz_res, _ = eval_arm_v1(f"{tag}: Frozen 8-Shot Dual-Sided (Zero LoRA)", m_frz, tok, test_items, sys_8p, sys_8r, dual=True, max_calls=4, max_tokens=max_tokens)
    (out_dir / "frozen_8shot_dual.json").write_text(json.dumps(frz_res, indent=2))
    del m_frz

    # 2. Round 0 Gentle Syntax-Bridge Anchor LoRA (breaks Mathlib tactic lock-in using ONLY the 16 tiny <=5 syntax anchors!)
    ad0, t_l0 = run_balanced_lora(model_path, anchors, [], sys_8p, sys_8r, work_dir / "r0", iters=30, lr=4e-5, num_layers=4)

    # 3. Round 1 Online Self-Play on 80 disjoint unlabeled stream props (ZERO labels!)
    m_r0, tok = mlx_lm.load(model_path, adapter_path=str(ad0))
    _, r1_receipts = eval_arm_v1(f"{tag}: VG-TTT Stream Self-Play (80 Unlabeled Props)", m_r0, tok, stream_items, sys_8p, sys_8r, dual=True, max_calls=4, explore_temp=0.35, max_tokens=max_tokens)
    (out_dir / "stream_receipts.json").write_text(json.dumps(r1_receipts, indent=2))
    print(f"  [{tag} Self-Play] Discovered {len(r1_receipts)}/80 Lean-verified receipts with ZERO labels!", flush=True)
    del m_r0

    # 4. Round 2 Balanced Replay-Buffer LoRA TTT (16x2 tiny anchors + ALL self-discovered stream receipts!)
    ad2, t_l2 = run_balanced_lora(model_path, anchors, r1_receipts, sys_8p, sys_8r, work_dir / "r2", iters=40, lr=3e-5, num_layers=4, resume=ad0 / "adapters.safetensors")

    # 5. Blind Held-Out 200-Prop Evaluation!
    m_ttt, tok = mlx_lm.load(model_path, adapter_path=str(ad2))
    one_m = None
    if run_one_sided:
        one_res, _ = eval_arm_v1(f"{tag}: Balanced VG-TTT One-Sided Prover ONLY (Held-Out 200)", m_ttt, tok, test_items, sys_8p, sys_8r, dual=False, max_calls=4, max_tokens=max_tokens)
        (out_dir / "vgttt_one_sided.json").write_text(json.dumps(one_res, indent=2))
        one_m = compute_metrics(one_res, 100)

    dual_res, _ = eval_arm_v1(f"{tag}: Balanced VG-TTT Dual-Sided + PARALLAX (Held-Out 200)", m_ttt, tok, test_items, sys_8p, sys_8r, dual=True, max_calls=4, max_tokens=max_tokens)
    (out_dir / "vgttt_dual.json").write_text(json.dumps(dual_res, indent=2))
    del m_ttt

    res = {
        "model_tag": tag,
        "model_path": model_path,
        "lora_r0_sec": round(t_l0, 1),
        "stream_receipts": f"{len(r1_receipts)}/80",
        "lora_r2_sec": round(t_l2, 1),
        "frozen_8shot_dual": compute_metrics(frz_res, 100),
        "vgttt_one_sided": one_m,
        "vgttt_dual": compute_metrics(dual_res, 100),
        "wall_sec": round(time.perf_counter() - t0, 1),
    }
    (out_dir / f"summary_{tag}_v1_0.json").write_text(json.dumps(res, indent=2))
    return res


def main() -> None:
    anchors = build_v1_0_anchors()
    sys_8p = make_8shot_system(anchors, "PROVE")
    sys_8r = make_8shot_system(anchors, "REFUTE")
    test_items = load_shuffled_items("math_parallax/math_parallax_v1_0_test.json", seed=42, include_label=True)
    stream_items = load_shuffled_items("math_parallax/math_parallax_v1_0_stream.json", seed=123, include_label=False)

    kimina = run_specialist("kimina_1_7b", str(SCRATCH / "kimina-prover-1.7b-4bit"), anchors, sys_8p, sys_8r, test_items, stream_items, run_one_sided=False, max_tokens=384)
    goedel = run_specialist("goedel_8b", str(SCRATCH / "goedel-prover-v2-8b-4bit"), anchors, sys_8p, sys_8r, test_items, stream_items, run_one_sided=True, max_tokens=384)

    combined = {"prereg": "PRE-NANO-028 (Part B: Specialists)", "kimina_1_7b": kimina, "goedel_8b": goedel}
    out_p = pathlib.Path("math_parallax/v1_0_runs/summary_specialists_v1_0.json")
    out_p.write_text(json.dumps(combined, indent=2))
    print("\n================ PRE-NANO-028 PART B (SPECIALISTS) SUMMARY ================", flush=True)
    print(json.dumps(combined, indent=2), flush=True)


if __name__ == "__main__":
    main()

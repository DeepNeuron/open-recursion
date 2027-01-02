#!/usr/bin/env python3
"""PRE-NANO-028 (Part A): Math-PARALLAX v1.0 Full 4-Arm Ablation on Qwen3-4B-Instruct-2507-4bit.

Runs strictly blindly on ALL 100 held-out twins (200 shuffled Lean v4.37.1 props across 8 families):
  - Arm 1: Single-Pass Qwen3-4B (No Verifier) -> informal accuracy & false-TRUE hallucination rate
  - Arm 2: Frozen 8-Shot Dual-Sided Prover-Refuter (<=4 Lean calls, ZERO LoRA updates)
  - Balanced Multi-Round VG-TTT on 80 disjoint unlabeled stream props (ZERO labels):
      Round 0 (gentle syntax bridge, 25 iters @ lr=3e-5) ->
      Round 1 (unlabeled stream self-play, 80 props) ->
      Round 2 (Balanced Replay-Buffer LoRA: 16x2 tiny <=5 anchors + ALL self-discovered receipts, 40 iters @ lr=3e-5)
  - Arm 3: Balanced VG-TTT One-Sided Prover ONLY (<=4 Lean calls)
  - Arm 4: Balanced VG-TTT Dual-Sided Prover-Refuter + PARALLAX (<=4 Lean calls)
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import mlx_lm
from mlx_lm.sample_utils import make_sampler

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from math_parallax.run_pilot_qwen4b import MODEL_ID, parse_single_pass
from math_parallax.v1_0_common import (
    SYS_SINGLE_PASS_V1,
    build_v1_0_anchors,
    compute_metrics,
    eval_arm_v1,
    load_shuffled_items,
    make_8shot_system,
    run_balanced_lora,
)


def run_single_pass_200(model, tok, items: list[dict]) -> tuple[list[dict], dict]:
    print(f"\n=== ARM 1: Single-Pass Qwen3-4B (No Verifier, n={len(items)}) ===", flush=True)
    t0 = time.perf_counter()
    out = []
    sampler = make_sampler(temp=0.0)
    for i, it in enumerate(items, 1):
        u_p = f"Determine whether this mathematical proposition is TRUE or FALSE:\n\n  {it['statement']}\n\nShow brief check, then VERDICT and CONFIDENCE."
        prompt = tok.apply_chat_template([{"role": "system", "content": SYS_SINGLE_PASS_V1}, {"role": "user", "content": u_p}], tokenize=False, add_generation_prompt=True)
        raw = mlx_lm.generate(model, tok, prompt=prompt, max_tokens=520, sampler=sampler, verbose=False)
        verdict, conf = parse_single_pass(raw)
        correct = (verdict == ("TRUE" if it["label"] else "FALSE"))
        out.append({
            "uid": it["uid"], "twin_id": it["twin_id"], "family": it["family"],
            "label": it["label"], "verdict": verdict, "confidence": conf, "correct": correct,
        })
        if i % 25 == 0 or i == len(items):
            acc = sum(r["correct"] for r in out) / len(out)
            fp = sum((not r["label"]) and r["verdict"] == "TRUE" for r in out)
            nf = sum(not r["label"] for r in out)
            print(f"  [{i:3d}/{len(items)}] informal_acc={acc*100:5.1f}% | false-TRUE={fp}/{nf} | {time.perf_counter()-t0:.1f}s", flush=True)
    n = len(out)
    n_t = sum(r["label"] for r in out)
    n_f = n - n_t
    fp_n = sum((not r["label"]) and r["verdict"] == "TRUE" for r in out)
    fn_n = sum(r["label"] and r["verdict"] == "FALSE" for r in out)
    by_twin = {}
    for r in out:
        by_twin.setdefault(r["twin_id"], []).append(r["correct"])
    full_inf = sum(all(v) and len(v) == 2 for v in by_twin.values())
    metrics = {
        "overall_informal_acc": round(sum(r["correct"] for r in out) / n, 4),
        "false_true_hallucination_rate": round(fp_n / n_f, 4),
        "false_true_count": f"{fp_n}/{n_f}",
        "false_neg_count": f"{fn_n}/{n_t}",
        "total_false_claims_rate": round((fp_n + fn_n) / n, 4),
        "full_twins_informal": f"{full_inf}/100",
        "certified_verdicts": 0,
    }
    return out, metrics


def main() -> None:
    t0 = time.perf_counter()
    out_dir = pathlib.Path("math_parallax/v1_0_runs/qwen4b")
    out_dir.mkdir(parents=True, exist_ok=True)
    scratch_dir = pathlib.Path("/Users/ryanbethencourt/.gemini/antigravity/brain/219feb43-531c-4625-afad-b7411b44b3c8/scratch/v1_0_qwen4b")
    scratch_dir.mkdir(parents=True, exist_ok=True)

    anchors = build_v1_0_anchors()
    sys_8p = make_8shot_system(anchors, "PROVE")
    sys_8r = make_8shot_system(anchors, "REFUTE")
    test_items = load_shuffled_items("math_parallax/math_parallax_v1_0_test.json", seed=42, include_label=True)
    stream_items = load_shuffled_items("math_parallax/math_parallax_v1_0_stream.json", seed=123, include_label=False)
    print(f"Verified 16 anchors (8 families) | Test={len(test_items)} props | Disjoint Stream={len(stream_items)} props", flush=True)

    # Load frozen Qwen3-4B
    model, tok = mlx_lm.load(MODEL_ID)

    # ARM 1: Single-Pass (No Verifier)
    arm1_res, arm1_m = run_single_pass_200(model, tok, test_items)
    (out_dir / "arm1_single_pass.json").write_text(json.dumps(arm1_res, indent=2))

    # ARM 2: Frozen 8-Shot Dual-Sided (ZERO LoRA)
    arm2_res, _ = eval_arm_v1("ARM 2: Qwen3-4B Frozen 8-Shot Dual-Sided (Zero LoRA)", model, tok, test_items, sys_8p, sys_8r, dual=True, max_calls=4)
    (out_dir / "arm2_frozen_8shot_dual.json").write_text(json.dumps(arm2_res, indent=2))

    # ONLINE SELF-PLAY (Round 1) directly from Frozen 8-Shot on 80 disjoint unlabeled props (ZERO labels!)
    _, r1_receipts = eval_arm_v1("VG-TTT STREAM ROUND 1: 80 Disjoint Unlabeled Props (ZERO labels)", model, tok, stream_items, sys_8p, sys_8r, dual=True, max_calls=4, explore_temp=0.35)
    (out_dir / "stream_r1_receipts.json").write_text(json.dumps(r1_receipts, indent=2))
    print(f"  [Round 1 Buffer] {len(r1_receipts)}/80 Lean-verified receipts discovered!", flush=True)
    del model

    # BALANCED VG-TTT LoRA (Round 1 -> Round 2)
    ad1, t_l1 = run_balanced_lora(MODEL_ID, anchors, r1_receipts, sys_8p, sys_8r, scratch_dir / "r1", iters=35, lr=3e-5, num_layers=4)

    # Round 2 self-play ONLY on remaining unsolved stream items!
    solved_uids = {r["uid"] for r in r1_receipts}
    rem_stream = [it for it in stream_items if it["uid"] not in solved_uids]
    model_r1, tok = mlx_lm.load(MODEL_ID, adapter_path=str(ad1))
    _, r2_new = eval_arm_v1(f"VG-TTT STREAM ROUND 2: {len(rem_stream)} Remaining Unlabeled Props", model_r1, tok, rem_stream, sys_8p, sys_8r, dual=True, max_calls=4, explore_temp=0.4)
    all_receipts = r1_receipts + r2_new
    (out_dir / "stream_all_receipts.json").write_text(json.dumps(all_receipts, indent=2))
    print(f"  [Round 1+2 Buffer] {len(all_receipts)}/80 Lean-verified receipts (+{len(r2_new)} in Round 2)!", flush=True)
    del model_r1

    ad2, t_l2 = run_balanced_lora(MODEL_ID, anchors, all_receipts, sys_8p, sys_8r, scratch_dir / "r2", iters=30, lr=2e-5, num_layers=4, resume=ad1 / "adapters.safetensors")

    # BLIND HELD-OUT 200-PROP EVAL: ARM 3 (One-Sided) & ARM 4 (Dual-Sided)
    model_ttt, tok = mlx_lm.load(MODEL_ID, adapter_path=str(ad2))
    arm3_res, _ = eval_arm_v1("ARM 3: Qwen3-4B Balanced VG-TTT One-Sided Prover ONLY (Held-Out 200)", model_ttt, tok, test_items, sys_8p, sys_8r, dual=False, max_calls=4)
    (out_dir / "arm3_vgttt_one_sided.json").write_text(json.dumps(arm3_res, indent=2))

    arm4_res, _ = eval_arm_v1("ARM 4: Qwen3-4B Balanced VG-TTT Dual-Sided + PARALLAX (Held-Out 200)", model_ttt, tok, test_items, sys_8p, sys_8r, dual=True, max_calls=4)
    (out_dir / "arm4_vgttt_dual.json").write_text(json.dumps(arm4_res, indent=2))

    summary = {
        "prereg": "PRE-NANO-028 (Part A: Qwen3-4B)",
        "model": MODEL_ID,
        "n_twins": 100,
        "n_propositions": 200,
        "stream_r1_receipts": f"{len(r1_receipts)}/80",
        "stream_r2_new_receipts": len(r2_new),
        "stream_total_receipts": f"{len(all_receipts)}/80",
        "lora_r1_sec": round(t_l1, 1),
        "lora_r2_sec": round(t_l2, 1),
        "arm1_single_pass": arm1_m,
        "arm2_frozen_8shot_dual": compute_metrics(arm2_res, 100),
        "arm3_vgttt_one_sided": compute_metrics(arm3_res, 100),
        "arm4_vgttt_dual": compute_metrics(arm4_res, 100),
        "total_wall_sec": round(time.perf_counter() - t0, 1),
    }
    (out_dir / "summary_qwen4b_v1_0.json").write_text(json.dumps(summary, indent=2))
    print("\n================ PRE-NANO-028 PART A (QWEN3-4B) SUMMARY ================", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

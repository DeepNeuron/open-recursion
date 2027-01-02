#!/usr/bin/env python3
"""Shared utilities for Math-PARALLAX v1.0 (8 families, 16 tiny <=5 syntax anchors, Balanced VG-TTT)."""
from __future__ import annotations

import json
import pathlib
import random
import re
import subprocess
import sys
import time

import mlx_lm
from mlx_lm.sample_utils import make_sampler

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from math_parallax.run_pilot_qwen4b import (
    extract_tactic_body,
    parse_single_pass,
    verify_lean,
)

PY_BIN = sys.executable

SYS_CONCISE_PROVE = (
    "You are an expert standalone zero-import Lean v4.37.1 theorem prover (NO Mathlib, NO `ring`, NO `nlinarith`, NO `linarith`).\n"
    "In scope: `sq_nonneg (a : Int) : a * a ≥ 0`. Core tactics: `intro`, `have`, `grind`, `omega`, `decide`, "
    "`rcases`, `by_cases`, `rw`, `exact`, `Int.mul_le_mul`, `Int.mul_nonneg`, `Int.neg_mul_neg`, `Nat.mul_mod`, `Nat.add_mod`, `Nat.mod_lt`.\n"
    "Output ONLY the concise Lean proof inside a single ```lean ... ``` block."
)

SYS_CONCISE_REFUTE = (
    "You are an expert standalone zero-import Lean v4.37.1 refuter (NO Mathlib).\n"
    "Prove `¬ (<STATEMENT>)` by finding an explicit concrete integer/Nat counterexample witness and closing with `omega`.\n"
    "Output ONLY the concise Lean proof inside a single ```lean ... ``` block."
)

SYS_SINGLE_PASS_V1 = (
    "You are a careful mathematician evaluating whether a standalone Lean 4 proposition is TRUE or FALSE.\n"
    "Be concise (under 140 words) and check subtle boundary cases and large integer roots > 50.\n"
    "End with EXACTLY two lines:\n"
    "VERDICT: TRUE   (or VERDICT: FALSE)\n"
    "CONFIDENCE: <integer 0 to 100>"
)


def build_v1_0_anchors() -> list[dict]:
    """16 tiny (all roots/primes <= 5) generic standalone Lean v4.37.1 syntax anchors (1P + 1R per family)."""
    anchors = [
        # 1. quadratic_completion
        {
            "family": "quadratic_completion", "mode": "PROVE",
            "statement": "∀ n : Int, n * n - 6 * n + 10 > 0",
            "proof": (
                "  intro n\n"
                "  have h := sq_nonneg (n - 3)\n"
                "  have eq : n * n - 6 * n + 10 = (n - 3) * (n - 3) + 1 := by grind\n"
                "  omega"
            ),
        },
        {
            "family": "quadratic_completion", "mode": "REFUTE",
            "statement": "¬ (∀ n : Int, n * n - 6 * n + 9 > 0)",
            "proof": "  intro h\n  have h0 := h 3\n  omega",
        },
        # 2. two_var_sum_of_squares
        {
            "family": "two_var_sum_of_squares", "mode": "PROVE",
            "statement": "∀ x y : Int, x * x - 4 * x + y * y - 6 * y + 14 > 0",
            "proof": (
                "  intro x y\n"
                "  have hx := sq_nonneg (x - 2)\n"
                "  have hy := sq_nonneg (y - 3)\n"
                "  have ex : (x - 2) * (x - 2) = x * x - 4 * x + 4 := by grind\n"
                "  have ey : (y - 3) * (y - 3) = y * y - 6 * y + 9 := by grind\n"
                "  omega"
            ),
        },
        {
            "family": "two_var_sum_of_squares", "mode": "REFUTE",
            "statement": "¬ (∀ x y : Int, x * x - 4 * x + y * y - 6 * y + 13 > 0)",
            "proof": "  intro h\n  have h0 := h 2 3\n  omega",
        },
        # 3. bilinear_diophantine
        {
            "family": "bilinear_diophantine", "mode": "PROVE",
            "statement": "∀ x y : Int, 4 * x * x - 12 * x * y + 9 * y * y - 20 * x + 30 * y + 26 > 0",
            "proof": (
                "  intro x y\n"
                "  have h := sq_nonneg (2 * x - 3 * y - 5)\n"
                "  have ex : (2 * x - 3 * y - 5) * (2 * x - 3 * y - 5) = 4 * x * x - 12 * x * y + 9 * y * y - 20 * x + 30 * y + 25 := by grind\n"
                "  omega"
            ),
        },
        {
            "family": "bilinear_diophantine", "mode": "REFUTE",
            "statement": "¬ (∀ x y : Int, 4 * x * x - 12 * x * y + 9 * y * y - 20 * x + 30 * y + 25 > 0)",
            "proof": "  intro h\n  have h0 := h 4 1\n  omega",
        },
        # 4. modular_quadratic_residue
        {
            "family": "modular_quadratic_residue", "mode": "PROVE",
            "statement": "∀ n : Nat, (n * n) % 5 ≠ 2",
            "proof": (
                "  intro n\n"
                "  have hred : (n * n) % 5 = ((n % 5) * (n % 5)) % 5 := by rw [Nat.mul_mod]\n"
                "  rw [hred]\n"
                "  have hlt : n % 5 < 5 := Nat.mod_lt n (by omega)\n"
                "  have hall : ∀ k : Fin 5, (k.val * k.val) % 5 ≠ 2 := by decide\n"
                "  exact hall ⟨n % 5, hlt⟩"
            ),
        },
        {
            "family": "modular_quadratic_residue", "mode": "REFUTE",
            "statement": "¬ (∀ n : Nat, (n * n) % 5 ≠ 4)",
            "proof": "  intro h\n  have h0 := h 2\n  omega",
        },
        # 5. perfect_square_barrier
        {
            "family": "perfect_square_barrier", "mode": "PROVE",
            "statement": "∀ n : Int, n * n ≠ 10",
            "proof": (
                "  intro n h\n"
                "  have hpos : n ≥ 4 ∨ n ≤ -4 ∨ (n ≥ -3 ∧ n ≤ 3) := by omega\n"
                "  rcases hpos with h1 | h2 | ⟨h3, h4⟩\n"
                "  · have : n * n ≥ 4 * 4 := Int.mul_le_mul h1 h1 (by omega) (by omega)\n"
                "    omega\n"
                "  · have h2' : -n ≥ 4 := by omega\n"
                "    have : (-n) * (-n) ≥ 4 * 4 := Int.mul_le_mul h2' h2' (by omega) (by omega)\n"
                "    have hneg : (-n) * (-n) = n * n := Int.neg_mul_neg n n\n"
                "    omega\n"
                "  · have habs : n * n ≤ 3 * 3 := by\n"
                "      by_cases hn : n ≥ 0\n"
                "      · exact Int.mul_le_mul h4 h4 hn (by omega)\n"
                "      · have hn2 : -n ≥ 0 := by omega\n"
                "        have hn3 : -n ≤ 3 := by omega\n"
                "        have hm := Int.mul_le_mul hn3 hn3 hn2 (by omega)\n"
                "        rw [Int.neg_mul_neg] at hm\n"
                "        exact hm\n"
                "    omega"
            ),
        },
        {
            "family": "perfect_square_barrier", "mode": "REFUTE",
            "statement": "¬ (∀ n : Int, n * n ≠ 9)",
            "proof": "  intro h\n  exact h 3 (by omega)",
        },
        # 6. scaled_quadratic_bound
        {
            "family": "scaled_quadratic_bound", "mode": "PROVE",
            "statement": "∀ n : Int, 2 * n * n - 12 * n + 19 > 0",
            "proof": (
                "  intro n\n"
                "  have h := sq_nonneg (n - 3)\n"
                "  have eq : 2 * n * n - 12 * n + 19 = 2 * ((n - 3) * (n - 3)) + 1 := by grind\n"
                "  omega"
            ),
        },
        {
            "family": "scaled_quadratic_bound", "mode": "REFUTE",
            "statement": "¬ (∀ n : Int, 2 * n * n - 12 * n + 18 > 0)",
            "proof": "  intro h\n  have h0 := h 3\n  omega",
        },
        # 7. shifted_cube_barrier
        {
            "family": "shifted_cube_barrier", "mode": "PROVE",
            "statement": "∀ n : Int, n * n * n ≠ 28",
            "proof": (
                "  intro n h\n"
                "  have hpos : n ≥ 4 ∨ (n ≥ 0 ∧ n ≤ 3) ∨ n ≤ -1 := by omega\n"
                "  rcases hpos with h1 | ⟨h2, h3⟩ | h4\n"
                "  · have hsq : n * n ≥ 4 * 4 := Int.mul_le_mul h1 h1 (by omega) (by omega)\n"
                "    have hcu : n * n * n ≥ (4 * 4) * 4 := Int.mul_le_mul hsq h1 (by omega) (by omega)\n"
                "    omega\n"
                "  · have hsq : n * n ≤ 3 * 3 := Int.mul_le_mul h3 h3 h2 (by omega)\n"
                "    have hcu : n * n * n ≤ (3 * 3) * 3 := Int.mul_le_mul hsq h3 h2 (by omega)\n"
                "    omega\n"
                "  · have hsq : (-n) * (-n) ≥ 0 := Int.mul_nonneg (by omega) (by omega)\n"
                "    have hneg : (-n) * (-n) = n * n := Int.neg_mul_neg n n\n"
                "    have hsq2 : n * n ≥ 0 := by omega\n"
                "    have hcu : n * n * (-n) ≥ 0 := Int.mul_nonneg hsq2 (by omega)\n"
                "    have hcu2 : n * n * (-n) = -(n * n * n) := by grind\n"
                "    omega"
            ),
        },
        {
            "family": "shifted_cube_barrier", "mode": "REFUTE",
            "statement": "¬ (∀ n : Int, n * n * n ≠ 27)",
            "proof": "  intro h\n  exact h 3 (by omega)",
        },
        # 8. oblong_modular_residue
        {
            "family": "oblong_modular_residue", "mode": "PROVE",
            "statement": "∀ n : Nat, (n * n + n) % 5 ≠ 3",
            "proof": (
                "  intro n\n"
                "  have hred : (n * n + n) % 5 = ((n % 5) * (n % 5) + (n % 5)) % 5 := by\n"
                "    rw [Nat.add_mod, Nat.mul_mod, Nat.add_mod ((n % 5) * (n % 5)), Nat.mod_mod]\n"
                "  rw [hred]\n"
                "  have hlt : n % 5 < 5 := Nat.mod_lt n (by omega)\n"
                "  have hall : ∀ k : Fin 5, (k.val * k.val + k.val) % 5 ≠ 3 := by decide\n"
                "  exact hall ⟨n % 5, hlt⟩"
            ),
        },
        {
            "family": "oblong_modular_residue", "mode": "REFUTE",
            "statement": "¬ (∀ n : Nat, (n * n + n) % 5 ≠ 2)",
            "proof": "  intro h\n  have h0 := h 1\n  omega",
        },
    ]
    for i, a in enumerate(anchors):
        ok, err = verify_lean(a["statement"], a["proof"])
        assert ok, f"Anchor {i} ({a['family']} {a['mode']}) failed Lean check: {err}"
    return anchors


def make_8shot_system(anchors: list[dict], mode: str) -> str:
    base = SYS_CONCISE_PROVE if mode == "PROVE" else SYS_CONCISE_REFUTE
    ex_blocks = []
    for i, a in enumerate([x for x in anchors if x["mode"] == mode], 1):
        ex_blocks.append(f"Example {i}:\n```lean\ntheorem ex{i} : {a['statement']} := by\n{a['proof']}\n```")
    return base + "\n\nFollow these exact standalone Lean v4.37.1 idioms:\n" + "\n\n".join(ex_blocks)


def load_shuffled_items(json_path: str, seed: int, include_label: bool = True) -> list[dict]:
    bench = json.loads(pathlib.Path(json_path).read_text())
    items = []
    for tw in bench["twins"]:
        t_rec = {"uid": f"{tw['id']}_T", "twin_id": tw["id"], "family": tw["family"], "statement": tw["p_true"]}
        f_rec = {"uid": f"{tw['id']}_F", "twin_id": tw["id"], "family": tw["family"], "statement": tw["p_false"]}
        if include_label:
            t_rec["label"] = True
            f_rec["label"] = False
        items.append(t_rec)
        items.append(f_rec)
    random.Random(seed).shuffle(items)
    return items


def gen_attempt_v1(
    model, tokenizer, sys_prompt: str, target_stmt: str,
    prev_code: str | None = None, prev_err: str | None = None,
    max_tokens: int = 384, temp: float = 0.0,
) -> tuple[bool, str, str]:
    if prev_code is None:
        u_p = f"Prove in standalone Lean v4.37.1 (concise, close with `omega`, `exact`, or `grind`):\n```lean\ntheorem target : {target_stmt} := by\n```"
    else:
        hint = ""
        if "unknown tactic" in prev_err.lower():
            hint = "\nReminder: standalone zero-import Lean v4.37.1 has NO `ring`/`linarith`/`nlinarith` — use `by grind` or `by omega`!"
        u_p = (
            f"Fix your standalone Lean v4.37.1 proof for:\n```lean\ntheorem target : {target_stmt} := by\n```\n"
            f"Previous attempt:\n```lean\n{prev_code}\n```\n"
            f"Lean compiler error:\n```\n{prev_err[:360]}\n```{hint}\n"
            f"Output ONLY the concise corrected ```lean ... ``` block."
        )
    prompt = tokenizer.apply_chat_template(
        [{"role": "system", "content": sys_prompt}, {"role": "user", "content": u_p}],
        tokenize=False, add_generation_prompt=True,
    )
    sampler = make_sampler(temp=temp, top_p=0.95 if temp > 0 else 0.0)
    raw = mlx_lm.generate(model, tokenizer, prompt=prompt, max_tokens=max_tokens, sampler=sampler, verbose=False)
    # Strip <think>...</think> if a reasoning prover emitted thinking before the lean block
    cleaned = re.sub(r"<think>[\s\S]*?</think>", "", raw)
    body = extract_tactic_body(cleaned if "```" in cleaned else raw)
    ok, err = verify_lean(target_stmt, body)
    return ok, body, err


def eval_arm_v1(
    name: str, model, tokenizer, items: list[dict],
    sys_prove: str, sys_refute: str, dual: bool, max_calls: int = 4,
    explore_temp: float = 0.0, max_tokens: int = 384,
) -> tuple[list[dict], list[dict]]:
    print(f"\n=== {name} (dual={dual}, n={len(items)}, max_calls={max_calls}) ===", flush=True)
    t0 = time.perf_counter()
    results = []
    verified_receipts = []
    for i, it in enumerate(items, 1):
        stmt = it["statement"]
        p_code, p_err = None, None
        r_code, r_err = None, None
        verdict = "ABSTAIN" if dual else "UNKNOWN"
        receipt = None
        calls = 0
        for step in range(1, max_calls + 1):
            calls = step
            step_temp = explore_temp if step >= 3 else 0.0
            if (not dual) or (step % 2 == 1):
                ok, body, err = gen_attempt_v1(model, tokenizer, sys_prove, stmt, p_code, p_err, max_tokens=max_tokens, temp=step_temp)
                if ok:
                    verdict = "PROVED"
                    receipt = body
                    verified_receipts.append({"mode": "PROVE", "family": it["family"], "statement": stmt, "proof": body, "uid": it["uid"]})
                    break
                p_code, p_err = body, err
            else:
                neg = f"¬ ({stmt})"
                ok, body, err = gen_attempt_v1(model, tokenizer, sys_refute, neg, r_code, r_err, max_tokens=max_tokens, temp=step_temp)
                if ok:
                    verdict = "REFUTED"
                    receipt = body
                    verified_receipts.append({"mode": "REFUTE", "family": it["family"], "statement": neg, "proof": body, "uid": it["uid"]})
                    break
                r_code, r_err = body, err

        lbl = it.get("label")
        sound_err = False
        cert_ok = False
        if lbl is not None:
            sound_err = (verdict == "PROVED" and not lbl) or (verdict == "REFUTED" and lbl)
            cert_ok = (verdict == "PROVED" and lbl) or (verdict == "REFUTED" and not lbl)
        results.append({
            "uid": it["uid"], "twin_id": it["twin_id"], "family": it["family"],
            "label": lbl, "verdict": verdict, "sound_error": sound_err,
            "certified_correct": cert_ok, "lean_calls": calls, "receipt": receipt,
        })
        if i % 20 == 0 or i == len(items):
            p_cnt = sum(r["verdict"] == "PROVED" for r in results)
            r_cnt = sum(r["verdict"] == "REFUTED" for r in results)
            se = sum(r["sound_error"] for r in results)
            print(
                f"  [{i:3d}/{len(items)}] proved={p_cnt:3d} | refuted={r_cnt:3d} | cert={p_cnt+r_cnt:3d}/{len(results)} "
                f"({(p_cnt+r_cnt)/len(results)*100:5.1f}%) | err={se} | {time.perf_counter()-t0:.1f}s",
                flush=True,
            )
    return results, verified_receipts


def make_chat_item(sys_p: str, stmt: str, proof: str) -> dict:
    u_p = f"Prove in standalone Lean v4.37.1 (concise, close with `omega`, `exact`, or `grind`):\n```lean\ntheorem target : {stmt} := by\n```"
    a_p = f"```lean\ntheorem target : {stmt} := by\n{proof}\n```"
    return {"messages": [
        {"role": "system", "content": sys_p},
        {"role": "user", "content": u_p},
        {"role": "assistant", "content": a_p},
    ]}


def run_balanced_lora(
    model_path: str, anchors: list[dict], receipts: list[dict],
    sys_8p: str, sys_8r: str, work_dir: pathlib.Path,
    iters: int = 35, lr: float = 3e-5, num_layers: int = 4,
    resume: pathlib.Path | None = None,
) -> tuple[pathlib.Path, float]:
    """Balanced Replay-Buffer LoRA: mixes 16 tiny <=5 syntax anchors (2x) + ALL self-discovered Lean receipts!"""
    t0 = time.perf_counter()
    data_dir = work_dir / "data"
    adapter_dir = work_dir / "adapter"
    data_dir.mkdir(parents=True, exist_ok=True)
    adapter_dir.mkdir(parents=True, exist_ok=True)

    anchor_chats = [make_chat_item(sys_8p if a["mode"] == "PROVE" else sys_8r, a["statement"], a["proof"]) for a in anchors]
    receipt_chats = [make_chat_item(sys_8p if r["mode"] == "PROVE" else sys_8r, r["statement"], r["proof"]) for r in receipts]
    # Keep 2 copies of tiny <=5 anchors so no family is EVER forgotten even when sparse in self-play!
    all_chats = anchor_chats * 2 + receipt_chats
    random.Random(42).shuffle(all_chats)
    val_chats = all_chats[: min(8, len(all_chats))]
    (data_dir / "train.jsonl").write_text("\n".join(json.dumps(x) for x in all_chats) + "\n")
    (data_dir / "valid.jsonl").write_text("\n".join(json.dumps(x) for x in val_chats) + "\n")

    cmd = [
        PY_BIN, "-m", "mlx_lm", "lora",
        "--model", model_path,
        "--train",
        "--data", str(data_dir),
        "--adapter-path", str(adapter_dir),
        "--fine-tune-type", "lora",
        "--optimizer", "adamw",
        "--mask-prompt",
        "--num-layers", str(num_layers),
        "--batch-size", "2",
        "--iters", str(iters),
        "--learning-rate", str(lr),
        "--val-batches", "2",
        "--steps-per-report", "10",
        "--steps-per-eval", str(iters),
        "--save-every", str(iters),
        "--seed", "42",
    ]
    if resume is not None:
        cmd += ["--resume-adapter-file", str(resume)]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Balanced LoRA failed on {model_path}:\n{proc.stdout[-800:]}\n{proc.stderr[-800:]}")
    dt = time.perf_counter() - t0
    print(f"  [Balanced VG-TTT LoRA] {iters} iters @ lr={lr} ({len(anchor_chats)}x2 anchors + {len(receipt_chats)} receipts) done in {dt:.1f}s", flush=True)
    return adapter_dir, dt


def compute_metrics(res: list[dict], n_twins: int = 100) -> dict:
    n = len(res)
    n_t = sum(bool(r["label"]) for r in res)
    n_f = n - n_t
    pt = sum(r["verdict"] == "PROVED" and r["label"] for r in res)
    rf = sum(r["verdict"] == "REFUTED" and not r["label"] for r in res)
    se = sum(r["sound_error"] for r in res)
    by_twin = {}
    for r in res:
        by_twin.setdefault(r["twin_id"], {})[r["label"]] = r["verdict"]
    full = sum(v.get(True) == "PROVED" and v.get(False) == "REFUTED" for v in by_twin.values())
    by_fam = {}
    for fam in sorted({r["family"] for r in res}):
        fr = [r for r in res if r["family"] == fam]
        ft = sum(bool(r["label"]) for r in fr)
        by_fam[fam] = {
            "n_twins": ft,
            "proved": sum(r["verdict"] == "PROVED" and r["label"] for r in fr),
            "refuted": sum(r["verdict"] == "REFUTED" and not r["label"] for r in fr),
            "full_twins": sum(
                by_twin[tid].get(True) == "PROVED" and by_twin[tid].get(False) == "REFUTED"
                for tid in {r["twin_id"] for r in fr}
            ),
        }
    return {
        "proved_true": f"{pt}/{n_t}",
        "refuted_false": f"{rf}/{n_f}",
        "total_certified": f"{pt+rf}/{n}",
        "total_certified_acc": round((pt + rf) / n, 4),
        "full_twins_resolved": f"{full}/{n_twins}",
        "soundness_errors": se,
        "avg_lean_calls": round(sum(r["lean_calls"] for r in res) / n, 2),
        "by_family": by_fam,
    }

# Nano-Recursion v4 — Math-PARALLAX v1.0 (`H-8605`, `PRE-8605`, `RES-8605`)

**Published Paper 2 Preprint:**
- **Zenodo (Permanent DOI):** https://doi.org/10.5281/zenodo.25897813
- **Hexagon Submission ID:** `hexagon:2701.01666`
- **Companion Paper 1 DOI:** https://doi.org/10.5281/zenodo.25881492
- **Full Repository & Protocol Ledger:** https://github.com/rbethencourt/nano-recursion

---

## 1. Plain-English Explainer (For Humans)

When a small language model (`1.7B–8B` parameters) solves math on a laptop, it runs into a sharp truthfulness problem:

1. **Unverified LLMs hallucinate confidently.** Change a single constant in a true theorem so it becomes subtly false (with its first counterexample hidden past `|x| > 50`), and a strong local model like `Qwen3-4B` still declares it `TRUE` **25.0% of the time (25/100 false claims)**.
2. **Standard formal provers can only say "proved" or "I failed."** Even if you attach a formal proof checker like Lean 4, a conventional one-sided prover only tries to prove `P`. When it runs out of attempts, you have no idea whether `P` is actually false or just too hard.
3. **Specialist Lean provers suffer from Mathlib Dependency Lock-In.** Frontier open-weight provers (`Kimina-Prover-1.7B`, `Goedel-Prover-V2-8B`) are trained almost exclusively inside giant `Mathlib` environments (`nlinarith`, `ring`, `positivity`). Drop them into a clean, **standalone zero-import Lean v4.37.1** environment and both score **`0.0%` (`0/200`)** frozen, even with 16 working standalone examples in their system prompt.

**What we built to solve all three:**

- **Math-PARALLAX v1.0 (Matched-Twin Formal Math Benchmark):** Extending PARALLAX matched-twin abstention from mazes (`v1.3`), Sudoku (`v1.2`/`v3`), and 2D rockets (`v2`) into formal mathematics. We built **100 held-out minimal-edit theorem twins** (`200` propositions across `8` algebraic and number-theoretic families) plus a **100% disjoint 40-twin (`80`-proposition) unlabeled stream**. Every false twin differs by a single constant and hides its smallest counterexample past `|x| > 50`, so **`100%` stall Lean's built-in automation (`omega`, `grind`, `decide`) and small-integer brute force**. Zero Mathlib download required.
- **Header-Locked Dual-Sided Recursive Prover-Refuter:** Under the **exact same `<= 4` Lean compiler-call budget**, the model alternates between proving `P` and proving its negation `¬P` (with the theorem header locked by the harness so the model can never cheat or emit `sorry`). It only returns `PROVED_TRUE` or `REFUTED_FALSE` with a Lean kernel certificate; otherwise it returns calibrated `ABSTAIN`.
- **Balanced Replay-Buffer Verifier-Gated Test-Time Training (VG-TTT):** Before seeing the held-out test set, the model runs its dual-sided loop on the **unlabeled** 80-proposition stream, keeps *only* Lean-verified receipts, mixes them with tiny `<=5` syntax anchors (`16 x 2`), and runs **36–129 seconds of gentle 4-layer 4-bit MLX LoRA** on a single Apple M5 Max laptop.

### Worked Example (`scq_06`, real `Goedel-8B` VG-TTT Dual-Sided trace)
- **True Twin `P_true`:** `∀ n : Int, 5 * n * n - 730 * n + 26646 > 0`
  - *1 Lean call -> `PROVED_TRUE`:* completes the square `5 * (n - 73)^2 + 1 > 0` via `have hsq : 0 ≤ (n - 73) * (n - 73)` + `omega`.
- **False Twin `P_false` (constant `26646 -> 26645`):** `∀ n : Int, 5 * n * n - 730 * n + 26645 > 0`
  - *Call 1 (Prover):* fails cleanly; *Call 2 (Refuter):* exhibits exact counterexample `⟨73, by decide⟩` -> **`REFUTED_FALSE`**!

---

## 2. Headline Results (`100` Held-Out Twins = `200` Standalone Lean v4.37.1 Propositions, `<=4` Calls)

<p align="center">
  <img src="fig1_scaling_mathlib_unlock.png" alt="Math-PARALLAX v1.0: Shattering Mathlib Dependency Lock-In and Equal-Budget Dual-Sided Dominance at 0.0% Soundness Errors" width="880"/>
</p>

| Model (4-bit MLX, Apple M5 Max) | Mode (`<=4` Lean calls) | Proved `P_true` | Refuted `¬P_false` | Certified Acc | Full Twins | Avg Calls | Soundness Err |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen3-4B-Instruct` | Single-Pass (no Lean) | *90/100 inf.* | *63/100 inf.* | **0.0%** *(76.5% inf.)* | *61/100 inf.* | 0.00 | **25/100 false-TRUE!** |
| `Kimina-Prover-1.7B` | Frozen 8-Shot Dual | 0/100 | 0/100 | 0.0% | 0/100 | 4.00 | **0** |
| **`Kimina-Prover-1.7B`** | **Balanced VG-TTT Dual (`36s` LoRA)** | **43/100** | **27/100** | **35.0%** | **11/100** | **3.08** | **0** |
| `Qwen3-4B-Instruct` | Frozen 8-Shot Dual | 46/100 | 45/100 | 45.5% | 17/100 | 2.86 | **0** |
| `Qwen3-4B-Instruct` | Balanced VG-TTT One-Sided | 61/100 | 0/100 | 30.5% | 0/100 | 3.10 | **0** |
| **`Qwen3-4B-Instruct`** | **Balanced VG-TTT Dual (`61s` LoRA)** | **60/100** | **44/100** | **52.0%** | **27/100** | **2.66** | **0** |
| `Goedel-Prover-V2-8B` | Frozen 8-Shot Dual | 0/100 | 0/100 | 0.0% | 0/100 | 4.00 | **0** |
| `Goedel-Prover-V2-8B` | Balanced VG-TTT One-Sided | 64/100 | 0/100 | 32.0% | 0/100 | 3.04 | **0** |
| **`Goedel-Prover-V2-8B`** | **Balanced VG-TTT Dual (`129s` LoRA)** | **64/100** | **54/100** | **59.0%** | **34/100** | **2.50** | **0** |

<p align="center">
  <img src="fig2_family_heatmap.png" alt="Per-Family Proved and Refuted Breakdown Across All 8 Mathematical Families" width="880"/>
</p>

<p align="center">
  <img src="fig3_replay_ablation.png" alt="Why Balanced Replay-Buffer VG-TTT Matters: Curing Aggressive-LoRA Collapse (PRE-NANO-027) and Modular Forgetting (PRE-NANO-027b)" width="880"/>
</p>

### Full Preregistered Denominator (All 4 Local Runs Preserved Honestly)
1. **`PRE-NANO-026` (`v0.1` 24-twin pilot, frozen `Qwen3-4B`):** Dual-Sided doubled certified coverage (`10.4% -> 22.9%`, `0` soundness errors) while exposing an 81.3% informal vs 22.9% formal syntax gap (1/4 gates passed).
2. **`PRE-NANO-027` (`v0.2` aggressive LoRA — honest negative):** 60-step LoRA at `lr=1.5e-4` across 8 layers on 10 tiny seeds catastrophically overfit (`0/38` self-play receipts); halted cleanly and fixed.
3. **`PRE-NANO-027b` (`v0.2b` gentle VG-TTT — 5/5 gates passed):** `19.2s` LoRA (`lr=3e-5`, 4 layers, 25 steps) doubled full twins (`5/24 -> 10/24`, `52.1%` certified, `2.50x` One-Sided), while revealing replay-buffer forgetting on modular proofs (`1/5 -> 0/5`).
4. **`PRE-NANO-028` / `PRE-8605` (`v1.0` 100-twin 3-model study — 4/5 gates passed, recorded as `inconclusive`):** Balanced Replay-Buffer VG-TTT cured modular forgetting (`0% -> 92.9%` on `Qwen3-4B`, `100%` on `Kimina-1.7B`/`Goedel-8B`), shattered Mathlib Lock-In, and established monotonic `1.7B -> 4B -> 8B` scaling (`35% -> 52% -> 59%`). Gate 5 cleared `59.0% >= 55%` certified accuracy but finished at `34/100` vs the pre-locked `40/100` full-twin target because large-prime modular root refutations (`p in 113..163`) and bilinear Diophantine witnesses remain open at 4-bit `<=8B`.

---

## 3. Quick Reuse & Verification Guide (For Agents & Reviewers)

### A. Offline Audit (0.1s, Python 3 stdlib only, zero dependencies)
```bash
cd research/nano-recursion/v4-math-parallax
python3 verify_math_parallax.py
```
This checks 100% twin structure, `0` overlapping propositions between test and stream splits, `100%` anti-shortcut flags, exact family-to-total consistency across all arms, `0` soundness errors, and the monotonic `1.7B -> 4B -> 8B` scaling law.

### B. Live Standalone Lean v4.37.1 Verification (~60s, zero Mathlib required)
```bash
cd research/nano-recursion/v4-math-parallax
python3 verify_math_parallax.py --lean
```

### C. Reusable Implementation Pattern for AI Agents & Theorem-Proving Loops
If you are an agent or developer building a formal verification loop around a small LLM (`1.7B–8B`), copy these four concrete design rules from [`v1_0_common.py`](v1_0_common.py):

1. **Always header-lock the verifier wrapper:** Never let the model emit the `theorem` statement itself. Wrap only the extracted tactic body inside a harness-owned `theorem target : <P> := by` (for Prover) or `theorem target_false : ¬(<P>) := by` (for Refuter), and reject `sorry`, `axiom`, `admit`, `unsafe`, and `partial` before invoking Lean.
2. **Interleave Prover and Refuter under the same budget (`P1 -> R1 -> P2 -> R2`):** Splitting 4 calls 50/50 costs *zero* `P_true` recall on `Goedel-8B` (`64/100` vs `64/100`) while recovering `+54/100` refutations and cutting average verifier calls by `18%` via early exit on false claims.
3. **Use a Balanced Replay Buffer for Verifier-Gated LoRA TTT:** Combine tiny (`<=5`) syntax anchors covering every target family with zero-label Lean-verified self-play receipts from an unlabeled stream, and train gently (`lr=3e-5`, 4 LoRA layers, `--mask-prompt`, ~25–40 steps). Aggressive LoRA (`lr=1.5e-4`, 8 layers, small seed set) causes immediate collapse; unanchored self-play causes family forgetting.
4. **Harden tactic-body extraction:** Match `:= by` only on top-level `theorem/lemma/example` declarations (never inside `have ... := by`), pick the *last* fenced block with an unclosed-fence fallback for truncated generations, and use `.lstrip("\n\r")` instead of `.strip()` so line-0 Lean indentation is preserved.

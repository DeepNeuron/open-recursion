# Nano-Recursion v1.1 — Hard 9x9 Sudoku (`H-0047`, `PRE-0051`, `RES-0050`)

Companion standalone repository (with animated Sudoku GIF, 3-panel milestone chart, and live interactive browser visualizer):
**https://github.com/rbethencourt/nano-recursion**

Follow-up cross-domain transfer study to PR [#270](https://github.com/DeepNeuron/open-recursion/pull/270) (`H-0046`, `PRE-0047..0050`, `RES-0046..0049` on 15x15 2D mazes).

## Summary (`PRE-0051` → `RES-0050`, Single Seed `seed=42`, Apple M5 Max MLX)
Both models share the identical Sudoku row/column/box 21-peer attention mask and Muon/AdamW optimizer recipe, trained 2,000 steps (`bs=64`) **exclusively on solvable unique-solution 9x9 Sudokus with 32–44 clues (`0` impossible puzzles in training)**:
* **Looped `modded-nanogpt`:** `2,495,241` params (`8.51x` smaller, `n_prelude=1, n_core=1, n_coda=1`, Bounded Fixed-Point Recall-Injection, trained in `123.44s`).
* **Flat `modded-nanogpt`:** `21,240,981` params (`12` layers, `d_model=384`, trained in `202.92s`).

| Hard 9x9 Sudoku Metric (`n = 500` unseen each) | 21.24M Flat | **2.50M Looped** (`8.51x` smaller) | Gate Status |
| :--- | ---: | ---: | :--- |
| **ID (`32–42 clues`) Exact Valid Board** | `79.4%` | **`97.0%`** (`K=48`; `K=64: 96.8%`) | `+17.6 pp`, ~0% deep-loop drift |
| **OOD-Hard (`22–28 clues`) Exact Valid Board** | `2.0%` | **`31.8%`** (`159/500` at `K=48`; `158/500 = 31.6%` at `K=64`) | **Gate 1: gain passed (`+29.8 pp`, `15.9x`), monotonicity through `K=64` missed** *(1-board dip)* |
| **Mixed (`60% ID + 40% OOD-Hard`) Exact Valid Board** | `48.4%` | **`70.2%`** (`K=48`; `K=64: 70.4%`) | `+21.8 pp` |
| **Adaptive Early-Exit (`bs=1` Mixed, `n=200`)** | — | `1.41x` (`98.56%` ret., `dh=0.08`) / `1.68x` (`93.53%`, `dh=0.12`) | **Gate 2 PARTIAL/FAIL** (`< 2.0x` bar) |
| **Zero-Shot Impossible (`ID+Imp`, no duplicate givens)** | `0.8739` AUROC (`2.34x`) | **`0.9537` AUROC (`15.01x` err cut)** (`22.4% → 1.49%`) | **Gate 3 PASSED (ID)** *(see definition & local-cue caveat below)* |
| **Zero-Shot Impossible (`OOD-Hard+Imp`, no duplicate givens)** | `0.3926` AUROC (`1.01x`) | `0.5904` AUROC (`1.13x` err cut) | Open limitation |

### Clarification on Gate 1 Monotonicity and "Hidden-Contradiction" Boards
* **Gate 1 split:** The `+25 pp` OOD-Hard accuracy gain passed (`31.8%` vs. `2.0%`, `+29.8 pp`), while strict monotonicity through `K=64` missed due to a one-board dip from `159/500` (`31.8%`) at `K=48` to `158/500` (`31.6%`) at `K=64` — reported as **gain passed, monotonicity through K=64 missed**, and now tracked separately as `gate1_monotonic_through_k64` in `run_pre_nano_005.py`.
* **Exact definition of "hidden" contradictions:** In `make_hidden_contradiction_split`, the givens contain **no duplicate digits in any row, column, or 3×3 box** and have zero global solutions, **but a blank cell can still have zero legal digits or a missing digit can have nowhere to go in a unit**. Independent review by `@DeepNeuron` on the regenerated splits showed that immediate candidate failures expose `310/500` (ID) and `127/500` (OOD-Hard) contradictions before filling any blanks, repeated naked-single propagation exposes `489/500` (ID) and `282/500` (OOD-Hard) cumulatively, and `11/500` (ID) / `218/500` (OOD-Hard) remain unresolved without guessing/backtracking. Thus local constraint-propagation cues remain available on many boards, leaving open which cues the network relies on.

Cumulative denominator across v1 (PR #270, 8 runs) + v1.1 (this PR, 2 runs): **10 / 10 runs** preserved. Single random seed (`seed=42`); multi-seed replication remains open work.

## Reproduction
```bash
python research/nano-recursion/v1.1/run_pre_nano_005.py --steps 2000 --batch-size 64 --seed 42
```

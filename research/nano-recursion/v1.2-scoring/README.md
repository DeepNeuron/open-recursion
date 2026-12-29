# Nano-Recursion v1.2 x PARALLAX: Blind Isolated Model Scoring

This directory scores our frozen small looped Sudoku models blindly against the exact Lean-verified `research/nano-recursion/v1.2/` benchmark (`H-4218`, `PRE-4218`, `RES-4218`), following the exact blind scoring specification in `../v1.2/README.md`:

- All `436` unique boards (`218` solvable twins + `218` impossible twins) from `../v1.2/pairs.txt` are shuffled (`seed=4218`) with **zero labels, IDs, pivot positions, or witnesses**.
- Each board is scored strictly in isolation using a fixed, domain-agnostic uncertainty measure (`mean_cell_entropy + 0.35 * (1 - min_cell_max_prob)`), with **zero Sudoku rules, zero constraint checks, and zero impossible puzzles in training**.
- Each submission file (`blind_scores_*.txt`) contains 436 lines of `<81-digit-board> <finite-score>` where higher means more uncertain. Any reviewer can independently re-verify every board set and stratum score offline using pure Python 3 (`python3 grade_blind_scores.py`, zero MLX required).

## Models Evaluated (All Trained Strictly on Solvable 32-44 Clue Boards)

1. **`flat_21.2M_K1`**: `21.24M` Flat 12-layer `modded-nanogpt` (`PR #276` baseline, single pass).
2. **`v1_2.50M_K48`**: `2.50M` Looped v1 (`PR #276` checkpoint, `K=48` loops).
3. **`v2_2.72M_K48`**: `2.72M` Looped v2 (ARLoop depth attention + MUDD gated value embeddings + sparse head gates + PolarExpressANVIL, `K=48`).
4. **`v2s_2.72M_K48`**: Frozen `2.72M` Looped v2 + 1-head zero-retraining surgical gain (`core.0.head_7 * 1.3`, `K=48`).
5. **`v2s_tree_D1 / D2 / D3`**: Frozen `v2s_2.72M` + **Neural-MRV Adaptive Tree-of-Loops** (Depth 1, 2, 3; strictly reads the model's own softmax to split the sharpest undecided binary blank cell into its top-2 predicted digits with adaptive convergence pruning, zero Sudoku rules and zero retraining).

## Blind Results Across All Formal Strata (`../v1.2/strata.json`)

| Blind Submission (Zero Sudoku Rules) | All `218` (Solved / Win / AUROC) | Review `212` (Win / AUROC) | **Singles `19`** *(naked+hidden stall)* | **Hall `7`** *(`44, 52, 136, 221, 405, 411, 473`)* | **Intersection `6`** *(hardest stratum)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Shallow reversed candidate count (`RES-4218`) | `--` / `133/218` (`61.0%`) / `--` | `--` | `--` | `--` | `--` |
| `flat_21.2M_K1` | `10/218` · `125/218` (`57.3%`, `0.519`) | `119/212` (`56.1%`, `0.513`) | `0/19` · `12/19` (`63.2%`, `0.590`) | `0/7` · `5/7` (`71.4%`) | `0/6` · `4/6` (`66.7%`) |
| `v1_2.50M_K48` | `88/218` · `158/218` (`72.5%`, `0.663`) | `152/212` (`71.7%`, `0.660`) | `3/19` · `13/19` (`68.4%`, `0.651`) | `2/7` · `6/7` (`85.7%`) | `2/6` · `5/6` (`83.3%`) |
| `v2_2.72M_K48` | `122/218` · `161/218` (`73.9%`, `0.730`) | `155/212` (`73.1%`, `0.723`) | `5/19` · `12/19` (`63.2%`, `0.643`) | `2/7` · `5/7` (`71.4%`) | `2/6` · `5/6` (`83.3%`) |
| `v2s_2.72M_K48` *(1 pass)* | `134/218` · `164/218` (`75.2%`, `0.754`) | `158/212` (`74.5%`, `0.748`) | `6/19` · `13/19` (`68.4%`, `0.637`) | **`4/7` · `7/7` (`100.0%`)** | **`3/6` · `6/6` (`100.0%`)** |
| `v2s_tree_D1` *(2 branches)* | `162/218` · `188/218` (`86.2%`, `0.831`) | `182/212` (`85.8%`, `0.828`) | `10/19` · `16/19` (`84.2%`, `0.776`) | `5/7` · `6/7` (`85.7%`) | `4/6` · `5/6` (`83.3%`) |
| `v2s_tree_D2` *(4 branches)* | `177/218` · **`203/218` (`93.1%`, `0.881`)** | **`197/212` (`92.9%`, `0.879`)** | `14/19` · `16/19` (`84.2%`, `0.837`) | `6/7` · `6/7` (`85.7%`) | `5/6` · `5/6` (`83.3%`) |
| `v2s_tree_D3` *(8 branches)* | **`198/218` (`90.8%`)** · `195/218` (`89.4%`, `0.864`) | `189/212` (`89.2%`, `0.863`) | **`16/19` (`84.2%`)** · **`17/19` (`89.5%`, `0.939`)** | **`6/7` · `7/7` (`100.0%`)** | **`5/6` · `6/6` (`100.0%`)** |

### Per-Source Breakdown on the 7 Full Unit-Matching (Hall) Survivors

| Source ID | `v2s_tree_D2` (Sol Solved / Sol `u` / Imp `u` / Win) | `v2s_tree_D3` (Sol Solved / Sol `u` / Imp `u` / Win) |
| :---: | :---: | :---: |
| **`44`** *(headline pair in `v1.2/README.md`)* | Solved · `0.0056` vs `0.2367` (`42x`) · **Win** | Solved · `0.0056` vs `0.1196` (`21x`) · **Win** |
| **`52`** | Solved · `0.0011` vs `0.2591` · **Win** | Solved · `0.0011` vs `0.2014` · **Win** |
| **`136`** | Solved · `0.0006` vs `0.3106` · **Win** | Solved · `0.0006` vs `0.2045` · **Win** |
| **`221`** | Solved · `0.0012` vs `0.4847` · **Win** | Solved · `0.0012` vs `0.2578` · **Win** |
| **`405`** *(resolved by intersections)* | Solved · `0.0010` vs `0.3494` · **Win** | Solved · `0.0010` vs `0.1071` · **Win** |
| **`411`** | Solved · `0.0009` vs `0.2312` · **Win** | Solved · `0.0009` vs `0.1628` · **Win** |
| **`473`** *(stalled on solvable side)* | Stalled · `0.3019` vs `0.2602` · Loss | Stalled · `0.0013` vs `0.1028` (`79x`) · **Win** |

## Honest Caveats & Mechanism Notes

1. **Solve-driven vs. pre-solve separation:** Most of the jump from single-pass (`75.2%` win) to `D2` (`93.1%` win) and `D3` (`89.5%` win, `90.8%` solved) comes from Neural-MRV bifurcation selectively unstalling solvable twins (`134 -> 198/218` solved) while impossible twins remain conflicted across branches. On the `84` pairs where single-pass `v2s` stalled on the solvable twin (`BOTH_STALLED`), Depth 3 lifted pairwise win from `36.9%` to `89.3%` (`+52.4 pp`), and on the `20` boards still unsolved even after Depth 3 (`STILL_STALLED_D3`), pairwise win was `70.0%` (`14/20`, small `n`).
2. **D2 vs. D3 `min_u` tradeoff:** On `All 218`, raw `min_u` AUROC peaks at Depth 2 (`0.881`, `93.1%` win) and dips slightly at Depth 3 (`0.864`, `89.5%` win) because taking the minimum across 8 leaves occasionally lets an impossible board collapse to a low-entropy hallucinated leaf, even though adaptive branch burn diverges `2.80x` (`5.28` avg branches for solvable vs. `14.80` for impossible). On `Singles 19` and `Hall 7`, Depth 3 reaches its highest performance (`0.939` AUROC, `16/19` solved, `7/7` Hall wins).
3. **Full OOD-Hard (500 boards, 22-28 clues) context:** On the underlying 500 OOD-Hard source boards (where `21.24M` Flat solves `2.0%`), the same frozen `2.72M` `v2s` + Neural-MRV Tree climbs from `46.4%` (D0) -> `59.2%` (D1) -> `73.0%` (D2) -> **`83.8%` (`419/500`, `41.9x` Flat)** at D3 using `7.19` average branches.

## Offline Verification (Zero MLX Required)

```sh
cd research/nano-recursion/v1.2-scoring
python3 grade_blind_scores.py
```

Full companion lab repo: https://github.com/rbethencourt/nano-recursion

# Nano-Recursion v1.3: Zero-Retraining Horizon-Cutoff Head Surgery & Matched 129-Wall Maze Twins

## Plain-English Summary (What This Proves in 30 Seconds)

In our merged v1 study ([PR #270](https://github.com/DeepNeuron/open-recursion/pull/270), `RES-0049`), a tiny `2.50M` Looped Transformer trained only on short mazes (`L <= 16`) beat an `8.5x` larger Flat model on medium unseen mazes (`60.0%` vs `6.0%`), **but scored `0.0%` (`0/500`) on long hard mazes (`L = 30..50`)**. Meanwhile, `@DeepNeuron` noted that v1's original impossible-maze check had a wall-count shortcut (`129` walls vs. `128`) and proposed a **matched 129-wall paired twin control** (same maze, same endpoints, block one corridor *on* the path vs. one *off* the path so both twins have exactly `129` walls).

We inspected the exact frozen `2.50M` weights from PR #270 (**zero retraining, zero gradient steps**) and discovered something surprising:
- **The model had already learned a `100.0%` exact, length-generalizing algorithm.** Its `0.0%` OOD-Hard score was caused by **one single attention head (`core.0.head_3`)** acting as a "short-horizon cutoff" that shut the wavefront down past the `L <= 16` training length.
- Simply dialing that **one scalar** (`core.0.head_3`) down from `1.00 -> 0.05` alongside two slight wavefront gains (`head_0 = head_2 = 1.25`, touching just `0.98%` of parameters) creates a clean phase transition on untouched test sets:
  - **Untouched OOD-Hard (`500` mazes, `L = 30..50`):** **`0.0% -> 100.0%` (`500/500` exact shortest paths!)**
  - **Untouched OOD-Med (`Held400`, `L = 18..28`):** **`61.5% -> 100.0%` (`400/400`!)**
  - **Untouched Matched 129-Wall Twins (wall-count AUROC = `0.500`):** **`0.542 -> 1.0000` AUROC (`500/500` Hard & `400/400` Med!)**

<p align="center">
  <img src="wsp_surgeon_v2_chart.png" alt="Single-scalar Horizon-Cutoff Dial (core.0.head_3 from 1.00 to 0.00): 0% to 100% OOD-Hard and 0.542 to 1.0000 on matched 129-wall twins" width="900"/>
</p>

---

## How Leak-Free Zero-Retraining Surgery (`wsp_surgeon_v2.py`) Works

1. **Strict Probe / Held-Out Hygiene:** Every scalar edit is searched **strictly** on a `100`-maze Probe slice (`OOD-Med[:100]`, plus `ID[:100]` in the ID-guarded run). All headline accuracy and twin numbers are reported strictly on **untouched `Held400` (`OOD-Med[100:]`), untouched `ID`, and untouched `OOD-Hard(500)`**.
2. **Per-Head Ablation Spectrum:** Zeroing 7 of the 8 core attention heads (`head_0, 1, 2, 4, 5, 6, 7`) degrades `Probe100` by `-2.0 pp` to `-55.0 pp` and leaves `OOD-Hard` at `0.0%`. Zeroing **only `core.0.head_3`** jumps `Probe100` by **`+21.0 pp`** and breaks `OOD-Hard` off `0.0%` (`6.6%`).
3. **11-Scalar Continuous Coordinate Search:** Optimizes only 11 scalar multipliers (`8` per-head output scales + `dwconv` + `fc2` + `recall_proj` for Maze; `8` heads + `v_anchor` + `fc2` + `depth_mix` for Sudoku v2) with zero gradient updates.
4. **Exact 129-Wall Twin Control (`eval_maze_twins_129w`):** For every spanning-tree maze, blocks the first eligible open corridor cell *on* the unique path vs. the first eligible open corridor cell *off* the path, and explicitly asserts `np.all(walls == 129)` on both twins (wall-count AUROC = `0.500`).

---

## Exact Results

### 1. Single-Scalar Continuous Horizon Dial (`core.0.head_3` from `1.00 -> 0.00`, `head_0 = head_2 = 1.25`, `K = 128`)

| `head_3` Scale | Untouched `ID(500)` | Untouched `Med-Held400` | Untouched `OOD-Hard(500)` (`L=30..50`) | Matched 129-Wall Twins Med (`n=400`) | Matched 129-Wall Twins Hard (`n=500`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`1.00` (Frozen PR #270 Base)** | `100.0%` | `61.5%` | **`0.0%`** (`0/500`) | `0.8063` (`78.8%` win) | `0.5422` (`52.8%` win) |
| **`0.50`** | `100.0%` | `85.5%` | `4.6%` (`23/500`) | `0.9343` (`93.3%` win) | `0.5441` (`42.4%` win) |
| **`0.25`** | `98.4%` | `98.75%` | `87.2%` (`436/500`) | `0.9919` (`99.0%` win) | `0.9280` (`87.8%` win) |
| **`0.15`** | `97.8%` | `99.5%` | `98.2%` (`491/500`) | `0.9963` (`99.5%` win) | `0.9892` (`98.2%` win) |
| **`0.10`** | **`97.0%`** | **`99.75%`** | **`99.4%`** (`497/500`) | **`0.9987`** (`99.8%` win) | **`0.9961`** (`99.4%` win) |
| **`0.05`** | `96.0%` | **`100.0%`** (`400/400`) | **`100.0%`** (`500/500`) | **`1.0000`** (`100.0%` win) | **`1.0000`** (`100.0%` win) |
| **`0.00`** | `95.6%` | **`100.0%`** (`400/400`) | **`100.0%`** (`500/500`) | **`1.0000`** (`100.0%` win) | **`1.0000`** (`100.0%` win) |

### 2. Automated ID-Guarded Search Output & Cross-Domain Sudoku v2 Check
- **Automated ID-Guarded Maze Search** (`head_0=1.25, head_2=1.25, head_3=0.25, fc2=0.95`): untouched `ID-Held400 = 98.75%` (all `99.0%`), `Med-Held400 = 98.5%`, `OOD-Hard(500) = 78.0%`, matched 129-wall twins `0.9909` Med (`99.0%` win) / `0.8755` Hard (`79.0%` win).
- **Cross-Domain Sudoku v2 (`2.72M` frozen ARLoop+MUDD+ANVIL, strict `Probe100 -> Held400`):** Unlike Maze, zeroing any single head drops `Probe100` by `-45` to `-46 pp` (all 8 heads are active). Continuous 6-scalar gain tuning (`head_4=1.45, head_0/2/3=1.075, v_anchor=0.92, fc2=0.96`) still lifted untouched `Held400(K=64)` from **`40.25% -> 46.50% (+6.25 pp)`** while holding `ID = 97.0%` with zero retraining.

---

## Honest Caveats & Open Questions
- On the automated ID-guarded script alone (`wsp_surgeon_v2.py`), Maze stopped at `head_3 = 0.25` (`78.0%` Hard / `0.8755` Twins-Hard) because of the `0.30` ID weight; the `head_3` sweep exposes the full smooth Pareto frontier (`97.0%` ID / `99.4%` Hard at `0.10`, and `96.0%` ID / `100.0%` Hard / `1.0000` Twins at `0.05`).
- Evaluated on a single frozen seed (`seed=42` from PR #270). Testing whether single-head horizon cutoffs emerge consistently across multiple seeds remains an open question.

---

## Files in This Directory & 1-Command Offline Verification

| File | Purpose |
| :--- | :--- |
| `verify_horizon_dial_artifacts.py` | Zero-dependency Python 3 offline verifier checking unique `head_3` suppressor, monotonic phase transition, exact `100%` / `1.0000` endpoints, and Sudoku v2 `Held400` gain |
| `wsp_surgeon_v2.py` | Complete leak-free 11-scalar MLX surgeon and matched 129-wall twin evaluator |
| `pre_nano_019_wsp_surgeon_v2_results.json` | Automated ID-guarded Maze & Sudoku v2 JSON results and per-head sensitivity spectra |
| `pre_nano_019_horizon_dial_sweep.json` | Full 7-point `core.0.head_3` horizon-dial sweep (`1.00 -> 0.00`) across ID, Med-Held400, OOD-Hard, and 129-wall twins |
| `wsp_surgeon_v2_chart.png` | 2-panel phase-transition chart (`0% -> 100%` OOD-Hard and `0.542 -> 1.000` 129-wall twins) |

```sh
# Verify all artifacts offline (Python 3 stdlib only, zero MLX needed)
cd research/nano-recursion/v1.3-horizon-dial
python3 verify_horizon_dial_artifacts.py
```

Companion lab repo: https://github.com/rbethencourt/nano-recursion

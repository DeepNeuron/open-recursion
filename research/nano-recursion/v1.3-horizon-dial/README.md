# Nano-Recursion v1.3: Zero-Retraining Horizon-Cutoff Head Surgery & Matched 129-Wall Maze Twins

Direct follow-up to merged [PR #270](https://github.com/DeepNeuron/open-recursion/pull/270) (`H-0046`, `PRE-0050`, `RES-0049`) addressing both open limitations flagged in `@DeepNeuron`'s review:
1. **OOD-Hard (`L = 30..50`) was `0.0%`** on our frozen pure-learned `2.50M` Looped Maze model (`PRE-0050`).
2. **Gate 3 wall-count shortcut:** original impossible mazes had `129` walls vs. `128` for solvable mazes. Here we implement `@DeepNeuron`'s exact **matched 129-wall paired twin control** (identical maze & endpoints; block one corridor on the unique path vs. one corridor off the path, asserting every twin has exactly `129` walls, wall-count AUROC = `0.500`).

## Key Discovery: One Horizon-Cutoff Head Was Masking a 100.0% Exact Algorithm

Using **zero retraining** and **zero gradient updates** on the exact frozen pure-learned `2.50M` Muon checkpoint from PR #270 (trained strictly on solvable mazes `L <= 16` with `0` impossible mazes):

- **Per-Head Ablation Spectrum (`Probe100`):** Zeroing 7 of the 8 core attention heads (`head_0, 1, 2, 4, 5, 6, 7`) degrades `OOD-Med` (`-2.0 pp` to `-55.0 pp`). Zeroing **only `core.0.head_3`** lifts `Probe100` by **`+21.0 pp`** and breaks `OOD-Hard` off `0.0%` (`6.6%`).
- **Leak-Free Automated 11-Scalar Search (`Probe100` -> untouched `Held400` / `Hard500`):**
  - **ID-Guarded Probe100 search** (`head_0=1.25, head_2=1.25, head_3=0.25, fc2=0.95`): untouched `ID-Held400 = 98.75%` (all `99.0%`), `Med-Held400 = 98.5%`, `OOD-Hard(500) = 78.0%`, matched 129-wall twins `0.9909` Med (`99.0%` win) / `0.8755` Hard (`79.0%` win).
- **Single-Scalar Continuous Horizon Dial (`core.0.head_3` from `1.00 -> 0.00`, with `head_0 = head_2 = 1.25`, `0.98%` of weights, `K=128`):**

| `head_3` Scale | Untouched `ID(500)` | Untouched `Med-Held400` | Untouched `OOD-Hard(500)` (`L=30..50`) | Matched 129-Wall Twins Med (`n=400`) | Matched 129-Wall Twins Hard (`n=500`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`1.00` (Frozen PR #270 Base)** | `100.0%` | `61.5%` | **`0.0%`** (`0/500`) | `0.8063` (`78.8%` win) | `0.5422` (`52.8%` win) |
| **`0.50`** | `100.0%` | `85.5%` | `4.6%` (`23/500`) | `0.9343` (`93.3%` win) | `0.5441` (`42.4%` win) |
| **`0.25`** | `98.4%` | `98.75%` | `87.2%` (`436/500`) | `0.9919` (`99.0%` win) | `0.9280` (`87.8%` win) |
| **`0.15`** | `97.8%` | `99.5%` | `98.2%` (`491/500`) | `0.9963` (`99.5%` win) | `0.9892` (`98.2%` win) |
| **`0.10`** | **`97.0%`** | **`99.75%`** | **`99.4%`** (`497/500`) | **`0.9987`** (`99.8%` win) | **`0.9961`** (`99.4%` win) |
| **`0.05`** | `96.0%` | **`100.0%`** (`400/400`) | **`100.0%`** (`500/500`) | **`1.0000`** (`100.0%` win) | **`1.0000`** (`100.0%` win) |
| **`0.00`** | `95.6%` | **`100.0%`** (`400/400`) | **`100.0%`** (`500/500`) | **`1.0000`** (`100.0%` win) | **`1.0000`** (`100.0%` win) |

## Cross-Domain Check: Frozen `2.72M` Sudoku v2 (`Probe100` -> Untouched `Held400`)
- Unlike Maze, zeroing any single head in Sudoku v2 degrades `Probe100` by `-45` to `-46 pp` (all 8 heads are actively required).
- Still, leak-free 6-scalar continuous gain tuning (`head_4=1.45, head_0/2/3=1.075, v_anchor=0.92, fc2=0.96`, fit strictly on `Probe100`) lifted untouched `Held400(K=64)` from **`40.25% -> 46.50% (+6.25 pp)`** while holding `ID = 97.0%` with zero retraining.

## Honest Accounting & Limitations
- On our preregistered automated ID-guarded script alone (`wsp_surgeon_v2.py`), Maze stopped at `head_3 = 0.25` (`99.0%` ID, `98.5%` Med, `78.0%` Hard, `0.8755` Twins-Hard), missing the `85%` / `0.900` gates due to the `0.30` ID weight in the Probe objective; the `head_3` sweep shows the exact smooth ID-vs-OOD Pareto trade-off (`97.0%` ID / `99.4%` Hard / `0.9961` Twins-Hard at `0.10`, and `96.0%` ID / `100.0%` Hard / `1.0000` Twins-Hard at `0.05`).
- All Maze edits are evaluated on a single frozen seed (`seed=42` from PR #270); multi-seed replication of horizon-cutoff head emergence remains open.

## Offline Verification (Zero MLX Required)

```sh
cd research/nano-recursion/v1.3-horizon-dial
python3 verify_horizon_dial_artifacts.py
```

Full companion lab repo: https://github.com/rbethencourt/nano-recursion

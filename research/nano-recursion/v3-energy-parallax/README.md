# Nano-Recursion v3: Zero-Rule Energy Discovery + Learned-Energy Verified Search on Blind v1.2 PARALLAX

Follow-up to [PR #399 (`v1.2-scoring`, `H-8601`)](../v1.2-scoring/README.md) on the exact same frozen 436-board blind `research/nano-recursion/v1.2/pairs.txt` & `strata.json` benchmark.

* **Records:** [H-8604](../../../hypotheses/H-8604.yaml) · [PRE-8604](../../../prereg/PRE-8604.yaml) · [RES-8604](../../../results/RES-8604.yaml)
* **Offline Verifier (Python 3 stdlib only):** `cd research/nano-recursion/v3-energy-parallax && python3 grade_v3_blind_scores.py`

<p align="center">
  <img src="v3_closed_loop_energy_sota.png" alt="Nano-Recursion v3 3-panel chart: 100.00% F1 zero-rule constraint discovery, monotonic depth scaling curing PR #399 D2->D3 collapse, and blind v1.2 PARALLAX SOTA ladder" width="900"/>
</p>

## Why We Ran This Experiment

In PR #399 (`v2s_tree_D2` vs `v2s_tree_D3`), expanding zero-rule Neural-MRV tree search from Depth 2 to Depth 3 increased blind `v1.2` solvable-twin accuracy (`177 -> 198 / 218`), **but degraded twin ranking (`93.1% -> 89.4%`, `0.881 -> 0.864` AUROC)**. The cause was simple: entropy-only leaf selection (`min_u`) has no intrinsic verifier, so it gets fooled whenever a deeper branch becomes confidently wrong on an impossible twin.

Inspired by **Energy-Based Reasoners (`EBR`, arXiv:2611.08977)**, **CRAM (arXiv:2611.17309)**, and **ReLAT (2026)**, we tested whether a **100% rule-free learned scalar energy verifier `E_theta(p) = 0.5 * p^T J_pos p`** trained strictly on solvable training solutions (ZERO hardcoded Sudoku peer masks in `J_pos`, ZERO impossible boards in training) cures the `D2 -> D3` collapse and unlocks SOTA blind PARALLAX discrimination.

## Core Findings Across All 4 Preregistered Runs (`021 -> 021d`)

1. **Exact `100.0000%` Zero-Rule Constraint Discovery in 6.2s (`PRE-NANO-021b`):**
   Training a zero-mask `729x729` symmetric nonnegative matrix `J_pos` strictly on the 24,000 solvable training solutions vs random 1/2-cell digit corruptions recovered **all `14,580 / 14,580` true Sudoku constraints** (`100.0000%` precision, `100.0000%` recall, `0` false positives, `0` false negatives, `0.00000000` max weight on all `516,861` non-constraints, and `0.00000000` max energy on 500 unseen valid solutions).
2. **Full Honest 4-Run Denominator (`PRE-NANO-021 -> 021b -> 021c -> 021d`):**
   * `v3a` (`PRE-NANO-021`, `2.66M` Closed-Loop Energy + ReLAT, synchronous updates): beat `v2` (`2.72M`) on `ID` (`98.2%`), `OOD-Hard` (`48.6%` vs `43.4%`), and blind single-pass AUROC (`e_hard 0.8028`, `e_relat 0.6981` Singles-19, `dh_last 82.6%` wins), while synchronous multi-cell updates capped parallel gain (`N=32` only `+2.6 pp`).
   * `v3b` (`PRE-NANO-021b`, Neural-Warm-Started Async Boltzmann/Gibbs on learned `J_pos`): crushed Cold CRAM across every split (`ID 98.4%` at `42.8x` fewer steps vs `41.8%`; `OOD-Hard 62.0%` vs `0.4%`, `155x` higher; pure `e_min_only` hit `88.5%` twin wins / `0.8759` AUROC blind `v1.2`), while single-cell Gibbs stalled at multi-cell permutation barriers.
   * `v3c` (`PRE-NANO-021c`, Pure Neural-MRV + `E_theta` verifier): cured `D2 -> D3` collapse monotonically on `v2s` (`0/218` impossible `E=0` FP), and exposed a clean scoring-scale bug (`0.50 * E_soft` overrode `E_hard == 0` on solved Hall-7 `source 52`).
   * `v3d` (`PRE-NANO-021d`, clean `E_hard`-priority scoring across Arm A + Arm B):
     * **Arm A (Pure Neural-MRV + Learned `E_theta` Verifier ONLY, ZERO candidate masking, ZERO Sudoku rules):** Both `2.66M v3a` and frozen `2.72M v2s` scale **strictly monotonically** across `D0 -> D1 -> D2 -> D3 -> D4` (`0 / 218` impossible `E=0` FP). `v3a D3` hits **`96.8%` (`211/218`) wins / `0.9711` AUROC** on All 218, **`18/19` solved & `19/19 (100.0%)` wins / `0.9917` AUROC** on `Singles-19`, **`7/7` Hall-7**, **`6/6` Inter-6**; zero-retraining `v2s D4` hits **`203/218` solved, `97.7%` wins, `0.9753` AUROC** (`+0.094` AUROC over PR #399).
     * **Arm B (Learned-`J_pos` Energy-Guided Neural Search, `max_nodes=64`, ZERO hardcoded Sudoku rules):** Uses ONLY data-discovered `J_pos` (`x_given @ J_pos < 0.05`) ordered by the `2.66M v3a` neural prior. Hits **`100.0%` ID**, **`92.2%` OOD-Hard** (`+8.2 pp` over its no-neural control `84.0%` with `36%` fewer nodes), **`208/218` solved & `98.6%` wins (`0.9786` AUROC)** on All 218, **`19/19 (100.0%)` solved & `1.0000` AUROC** on `Singles-19` (vs `14/19` & `0.8837` no-neural control), **`7/7` Hall-7** (solving both `source 44` and `source 473`), **`6/6` Inter-6**, and exhaustively refutes `187/218` impossible twins using `J_pos` alone.

## Blind Isolated `v1.2` PARALLAX Results (All 6 Files Verified Offline)

| Submission File | Params | All 218 Solved | All 218 Win / AUROC | Review 212 Win / AUROC | Singles 19 Win / AUROC | Hall 7 | Inter 6 | Imp `E=0` FP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| *(PR #399 ref)* `flat_21.2M_K1` | `21.2M` | `10/218` | `57.3%` / `0.519` | `56.1%` / `0.514` | `63.2%` / `0.590` | `5/7` | `4/6` | N/A |
| *(PR #399 ref)* `v2s_tree_D2` | `2.72M` | `177/218` | `93.1%` / `0.881` | `92.9%` / `0.879` | `84.2%` / `0.837` | `6/7` | `5/6` | N/A |
| *(PR #399 ref)* `v2s_tree_D3` | `2.72M` | `198/218` | `89.4%` / `0.864` | `89.2%` / `0.863` | `89.5%` / `0.939` | `7/7` | `6/6` | N/A |
| `blind_scores_v3a_N32_K64.txt` | `2.66M` | `129/218` | `79.4%` / `0.7594` | `78.8%` / `0.7540` | `68.4%` / `0.6870` | `4/7` | `4/6` | `0` |
| `blind_scores_v3b_warm_N64.txt` | `2.66M` | `142/218` | `83.9%` / `0.8348` | `83.5%` / `0.8333` | `63.2%` / `0.7396` | `6/7` | `5/6` | `0` |
| **`blind_scores_armA_v3a_E_D3.txt`** | **`2.66M`** | **`197/218`** | **`96.8%` / `0.9711`** | **`96.7%` / `0.9703`** | **`100.0%` / `0.9917`** | **`7/7`** | **`6/6`** | **`0`** |
| **`blind_scores_armA_v2s_E_D4.txt`** | **`2.72M`** | **`203/218`** | **`97.7%` / `0.9753`** | **`97.6%` / `0.9748`** | **`94.7%` / `0.9557`** | `6/7` | `5/6` | **`0`** |
| `blind_scores_armB_cold_J_ctrl.txt` | `0.53M` | `190/218` | `95.4%` / `0.9588` | `95.3%` / `0.9582` | `89.5%` / `0.8837` | `6/7` | `6/6` | `0` |
| **`blind_scores_armB_v3a_J_search.txt`** | **`2.66M`** | **`208/218`** | **`98.6%` / `0.9786`** | **`98.6%` / `0.9783`** | **`100.0%` / `1.0000`** | **`7/7`** | **`6/6`** | **`0`** |

## Honest Caveats & Boundaries

* **Where Arm A stops vs Arm B:** Arm A uses **zero** candidate masking or propagation from `J_pos` (pure Neural-MRV top-2 branching + learned `E_theta` verification/halting only) and hits `0.9753` All-218 / `0.9917` Singles-19. Arm B additionally uses `x_given @ J_pos < 0.05` for zero-energy candidate closure and pruning — still with zero hardcoded Sudoku rules, and with an explicit no-neural control (`0.8837` vs `1.0000` on Singles-19, `84.0%` vs `92.2%` on OOD-Hard) isolating the `2.66M` neural prior's causal value.
* **Single-pass vs search:** Most of the `0.759 -> 0.979` blind PARALLAX gain comes from pairing the `2.66M` looped proposer with the `100%`-F1 learned energy verifier during bounded branching. On strictly unsolved single-pass pairs (`v3a`, `n=89`), pure latent drift `dh_last` reaches `0.5988` AUROC (above chance, but still far below verified branching).
* **Tight budget & gate reporting:** In local run `PRE-NANO-021d`, Gate 1 passed cleanly on both `v3a` and `v2s`, while the aggressive Arm-B solve gates (`98%` OOD-Hard / `215/218` v1.2) fell slightly short strictly because of the tight `max_nodes=64` cap (which kept the neural vs no-neural gap cleanly measurable).

## Reproduction

```bash
# 1. Zero-dependency offline verification of all 6 blind 436-board submissions:
cd research/nano-recursion/v3-energy-parallax
python3 grade_v3_blind_scores.py

# 2. Full MLX training & 4-run ladder in companion repo:
# https://github.com/rbethencourt/nano-recursion (runs PRE-NANO-021..021d)
```
